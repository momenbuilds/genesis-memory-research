"""Phase 5 LongMemEval systems on a fresh split (p5dev / p5conf).

Systems:
  hybrid_5, hybrid_10   session-level hybrid (re-run on fresh split)
  turn_10, turn_20      turn-level hybrid retrieval (fine granularity)
  mq_10                 LLM query expansion (3 search queries) -> union -> top-10 sessions
  cert                  certificate-triggered progressive evidence reading
                        (session relevance votes via the free reader + fixed-share
                         filter + exact backward certificate)
  stat_stop             statistical stopping baseline (confidence threshold on votes)
  det_stop              deterministic stopping baseline (fixed number of sessions)

All systems use the same reader, prompt template, embed model, and judge; all
extra calls (query expansion, relevance votes) are counted in tokens/calls.
"""
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

from src.llm import explabs
from src.llm.retrieval import BM25, rank, hybrid, normalize
from src.memory.filter import transition

ROOT = ("/Users/momen/Desktop/CODE/SaaS Development/research/memory"
        "/LongMemEval/data/longmemeval_s_cleaned.json")
SPLIT = "results/statistics/lmeval_split_p5.json"
READER = "deepseek-v4.1-flash-1214-uncensored:free"
EMBED_MODEL = "text-embedding-3-small"
MAX_CHARS = 6000

PROMPT = ("I will give you several history chats between you and a user. "
          "Please answer the question based on the relevant chat history."
          "\n\n\nHistory Chats:\n\n{}\n\nCurrent Date: {}\nQuestion: {}\nAnswer:")

COT_PROMPT = ("I will give you several history chats between you and a user. "
              "Please answer the question based on the relevant chat history. "
              "Answer the question step by step: first extract all the relevant "
              "information, and then reason over the information to get the "
              "answer.\n\n\nHistory Chats:\n\n{}\n\nCurrent Date: {}\n"
              "Question: {}\nAnswer (step by step):")

PAID_READER = "deepseek-v4.1-flash"


def sess_text(session, max_chars=None):
    parts = []
    for t in session:
        c = t["content"]
        if max_chars:
            c = c[:max_chars]
        parts.append(f"{t['role'].upper()}: {c}")
    return "\n".join(parts)


def fmt_sessions(sessions, dates, idxs):
    return "\n\n".join(f"### Session {j} [{dates[j]}]\n{sess_text(sessions[j])}"
                       for j in idxs)


def cosine(qv, sv):
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))
    def norm(a):
        return sum(x * x for x in a) ** 0.5
    qn = norm(qv) or 1
    return [dot(qv, v) / (qn * (norm(v) or 1)) for v in sv]


def ask(q, qdate, ctx, max_tokens=256, cot=False, reader=READER):
    p = COT_PROMPT if cot else PROMPT
    r = explabs.chat(reader, [{"role": "user", "content": p.format(ctx, qdate, q)}],
                     max_tokens=max_tokens, temperature=0.0, reasoning="none")
    return (r.get("content") or "").strip(), r


def session_scores(qd):
    sessions, dates = qd["haystack_sessions"], qd["haystack_dates"]
    q = qd["question"]
    bm = BM25([sess_text(s, MAX_CHARS) for s in sessions])
    bs = bm.score(q)
    qv = explabs.embed([q], EMBED_MODEL)[0]
    sv = explabs.embed([sess_text(s, MAX_CHARS) for s in sessions], EMBED_MODEL)
    ds = cosine(qv, sv)
    return bs, ds


def build_turns(qd):
    out = []
    for si, (sess, date) in enumerate(zip(qd["haystack_sessions"], qd["haystack_dates"])):
        for ti, t in enumerate(sess):
            out.append((si, ti, date, t["role"], t["content"]))
    return out


def turn_rank(qd):
    turns = build_turns(qd)
    texts = [f"{d} {role.upper()}: {c[:2000]}" for si, ti, d, role, c in turns]
    bm = BM25(texts)
    bs = bm.score(qd["question"])
    et = [f"{role.upper()}: {c[:1000]}" for si, ti, d, role, c in turns]
    qv = explabs.embed([qd["question"]], EMBED_MODEL)[0]
    sv = explabs.embed(et, EMBED_MODEL)
    ds = cosine(qv, sv)
    return rank(hybrid(bs, ds, 0.5)), turns


def fmt_turns(turns, sel_idx):
    """Group selected turn indices by session in chronological order."""
    sel = sorted(sel_idx, key=lambda i: (turns[i][0], turns[i][1]))
    lines = []
    last_si = None
    for i in sel:
        si, ti, d, role, c = turns[i]
        if si != last_si:
            lines.append(f"\n### Session {si} [{d}]")
            last_si = si
        lines.append(f"{role.upper()}: {c[:1500]}")
    return "\n".join(lines).strip()


def expand_queries(q):
    """3 LLM-generated search queries (counted as extra calls)."""
    p = (f"A user asked: {q}\nWrite three short keyword search queries (one per "
         f"line, no numbering, no explanation) that would help find the answer in "
         f"the user's chat history.")
    r = explabs.chat(READER, [{"role": "user", "content": p}],
                     max_tokens=80, temperature=0.0, reasoning="none")
    txt = r.get("content") or ""
    qs = [ln.strip(" -*•\t") for ln in txt.splitlines() if ln.strip()]
    return [x for x in qs if x][:3], r


def relevance_vote(q, snippet):
    """Binary vote: does this excerpt contain information needed to answer q?"""
    p = (f"Question: {q}\n\nExcerpt from the user's chat history:\n{snippet[:1200]}\n\n"
         "Does this excerpt contain information that helps answer the question? "
         "Answer YES or NO only.")
    r = explabs.chat(READER, [{"role": "user", "content": p}],
                     max_tokens=5, temperature=0.0, reasoning="none")
    txt = (r.get("content") or "").strip().upper()
    return (1 if txt.startswith("YES") else 0), r


def cert_stop(votes, reset=32):
    """Fixed-share filter over K=2 procedures on the vote sequence + exact
    backward certificate. votes are in rank order (best first).

    The log is ordered worst->best so the backward scan reads best-first.
    Returns (n_read, certified, decision): number of top-ranked candidate votes
    consumed before the relevance decision is fixed; whether certified before
    exhaustion; and the decision (1 = relevant-state heavier).
    """
    log = [(9, 1) if v else (1, 9) for v in votes[::-1]]
    size = len(log)
    d = [1, -1]                       # query: is the "relevant" state heavier?
    for used in range(size):
        d = transition(d, reset)
        if min(d) >= 0:
            return used, True, 1
        if max(d) < 0:
            return used, True, 0
        row = log[size - used - 1]    # read newest-first (best candidate first)
        d = [x * l for x, l in zip(d, row)]
    return size, False, int(sum(d) >= 0)


def run_system(qd, sysname, gcfg):
    """Return record dict (hypothesis empty if not applicable)."""
    q, qdate = qd["question"], qd["question_date"]
    cot = sysname.endswith("_cot")
    paid = sysname.endswith("_paid")
    reader = PAID_READER if paid else READER
    sessions, dates = qd["haystack_sessions"], qd["haystack_dates"]
    sids = qd["haystack_session_ids"]
    gold = set(qd.get("answer_session_ids", []))
    usage_tokens = 0
    calls = 0
    extra = {}

    def add(r):
        nonlocal usage_tokens, calls
        usage_tokens += (r.get("prompt_tokens") or 0) + (r.get("completion_tokens") or 0)
        calls += 1

    if sysname.startswith("hybrid_"):
        k = int(sysname.split("_")[1])
        bs, ds = session_scores(qd)
        idxs = sorted(rank(hybrid(bs, ds, 0.5))[:k])
        ctx = fmt_sessions(sessions, dates, idxs)
        ans, r = ask(q, qdate, ctx, max_tokens=(512 if cot else 256), cot=cot, reader=reader)
        add(r)
        used = idxs
    elif sysname.startswith("turn_"):
        k = int(sysname.split("_")[1])
        rk, turns = turn_rank(qd)
        sel = rk[:k]
        ctx = fmt_turns(turns, sel)
        ans, r = ask(q, qdate, ctx)
        add(r)
        used = sorted({turns[i][0] for i in sel})
    elif sysname.startswith("mq_"):
        k = int(sysname.split("_")[1])
        qs, r0 = expand_queries(q)
        add(r0)
        bs, ds = session_scores(qd)
        bm = BM25([sess_text(s, MAX_CHARS) for s in sessions])
        qv = explabs.embed(qs + [q], EMBED_MODEL)
        sv = explabs.embed([sess_text(s, MAX_CHARS) for s in sessions], EMBED_MODEL)
        all_rank = {}
        for qi, query in enumerate(qs + [q]):
            bq = bm.score(query)
            dq = cosine(qv[qi], sv)
            rq = rank(hybrid(bq, dq, 0.5))
            for pos, sidx in enumerate(rq[:k]):
                all_rank[sidx] = min(all_rank.get(sidx, 10 ** 9), pos)
        top = sorted(all_rank, key=lambda i: all_rank[i])[:k]
        idxs = sorted(top)
        ctx = fmt_sessions(sessions, dates, idxs)
        ans, r = ask(q, qdate, ctx)
        add(r)
        used = idxs
        extra["n_queries"] = len(qs)
    elif sysname in ("cert", "stat_stop", "det_stop"):
        k = int(gcfg.get("cert_k", "20"))
        bs, ds = session_scores(qd)
        rk = rank(hybrid(bs, ds, 0.5))[:k]
        # best-matching turn snippet per candidate (turn embeddings are cached)
        tr, turns = turn_rank(qd)
        snip = {}
        for ti in tr:
            si = turns[ti][0]
            if si in rk and si not in snip:
                snip[si] = turns[ti][4][:1200]
        votes = []
        for si in rk:
            v, r = relevance_vote(q, snip.get(si) or sess_text(sessions[si])[:1200])
            add(r)
            votes.append(v)
        if sysname == "cert":
            nread, certified, cdec = cert_stop(votes)
            if certified and cdec == 1:
                chosen = rk[:max(1, nread)]
            else:
                chosen = rk
            extra["cert_nread"] = nread
            extra["certified"] = int(certified)
            extra["cert_dec"] = cdec
        elif sysname == "stat_stop":
            # statistical stopping: keep candidates while running relevance rate>=tau
            tau = float(gcfg.get("tau", "0.5"))
            chosen = []
            hits = 0
            for i, si in enumerate(rk):
                chosen.append(si)
                hits += votes[i]
                rate = hits / (i + 1)
                if i + 1 >= 3 and rate < tau:
                    break
            extra["nread"] = len(chosen)
        else:  # det_stop: fixed number of candidates (5)
            chosen = rk[:5]
            extra["nread"] = len(chosen)
        idxs = sorted(chosen)
        ctx = fmt_sessions(sessions, dates, idxs)
        ans, r = ask(q, qdate, ctx)
        add(r)
        used = idxs
    else:
        raise ValueError(sysname)

    return {
        "question_id": qd["question_id"], "question_type": qd["question_type"],
        "system": sysname, "hypothesis": ans,
        "prompt_tokens": usage_tokens, "completion_tokens": None,
        "cost_usd": 0.0, "calls": calls,
        "n_sessions_used": len(used), "ctx_chars": None,
        "gold_in_ctx": int(bool(gold & {sids[i] for i in used})),
        "gold_all_in_ctx": int(gold <= {sids[i] for i in used}),
        "extra": extra,
    }


def run(split, systems, limit=None, workers=4, gcfg=None):
    gcfg = gcfg or {}
    data = json.load(open(ROOT))
    idxs = json.load(open(SPLIT))[split]
    if limit:
        idxs = idxs[:limit]
    out_path = f"results/raw/lmeval_{split}.jsonl"
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                r = json.loads(line)
                done.add((r["question_id"], r["system"]))
            except Exception:
                pass
    todo = []
    for qi in idxs:
        qid = data[qi]["question_id"]
        need = [s for s in systems if (qid, s) not in done]
        if need:
            todo.append((qi, need))
    f = open(out_path, "a")
    lock = threading.Lock()

    def work(item):
        qi, need = item
        qd = data[qi]
        for s in need:
            try:
                rec = run_system(qd, s, gcfg)
                rec["idx"] = qi
                line = json.dumps({k: rec.get(k) for k in
                                   ("question_id", "system", "n_sessions_used",
                                    "gold_in_ctx", "gold_all_in_ctx")})
                with lock:
                    print(line, flush=True)
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
            except Exception as e:
                with lock:
                    print("ERR", qd["question_id"], s, repr(e)[:200], flush=True)

    if workers <= 1:
        for it in todo:
            work(it)
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(work, todo))
    f.close()


if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "p5dev"
    systems = sys.argv[2].split(",") if len(sys.argv) > 2 else ["hybrid_5", "hybrid_10", "turn_10"]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    workers = int(os.environ.get("WORKERS", "4"))
    gcfg = {"cert_k": os.environ.get("CERT_K", "10"),
            "tau": os.environ.get("TAU", "0.5")}
    run(split, systems, limit=limit, workers=workers, gcfg=gcfg)
