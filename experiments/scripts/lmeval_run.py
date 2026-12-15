"""LongMemEval-S harness: baselines and Genesis variants, resumable + cached.

Reads the frozen split (results/statistics/lmeval_split.json), builds contexts,
calls the reader (cached), and writes per-question hypotheses incrementally.
Evaluation (official LLM-judge prompt style) is a separate step.

Systems:
  full        all sessions, chronological, with dates
  bm25_k      top-k sessions by BM25
  dense_k     top-k by embedding cosine (cached embeddings)
  hybrid_k    top-k by 0.5*BM25 + 0.5*dense
  temporal_k  k most recent sessions (by date)
  genesis     hybrid retrieval + chronological, date-aware ordering of evidence
"""
import json
import os
import sys
from src.llm import explabs, cache
from src.llm.retrieval import BM25, rank, hybrid, normalize

ROOT = ("/Users/momen/Desktop/CODE/SaaS Development/research/memory"
        "/LongMemEval/data/longmemeval_s_cleaned.json")
SPLIT = "results/statistics/lmeval_split.json"
READER = "deepseek-v4.1-flash-1214-uncensored:free"
EMBED_MODEL = "text-embedding-3-small"
MAX_EMBED_CHARS = 6000

PROMPT = ("I will give you several history chats between you and a user. "
          "Please answer the question based on the relevant chat history."
          "\n\n\nHistory Chats:\n\n{}\n\nCurrent Date: {}\nQuestion: {}\nAnswer:")

ADAPTIVE_PROMPT = (PROMPT + "\n\nIf the history chats do not contain enough "
                   "information to answer the question, reply exactly: INSUFFICIENT")

CONF_PROMPT = (PROMPT + "\n\nReply in exactly this format:\nANSWER: <your answer>\n"
               "CONFIDENCE: <integer 0-100>")


def answer_adaptive(qd, ranked, stages=(3, 8, 16)):
    """Progressive expansion: start small, escalate while the reader says
    INSUFFICIENT. Returns (hypothesis, meta, k_used, tokens_total, escalated)."""
    sessions, dates = qd["haystack_sessions"], qd["haystack_dates"]
    q, qdate = qd["question"], qd["question_date"]
    tokens = 0
    cost = 0.0
    ans = ""
    k_used = stages[0]
    escalated = False
    meta = {}
    for i, k in enumerate(stages):
        idxs = sorted(ranked[:k])
        ctx = fmt_sessions(sessions, dates, idxs)
        msg = [{"role": "user", "content": ADAPTIVE_PROMPT.format(ctx, qdate, q)}]
        r = explabs.chat(READER, msg, max_tokens=256, temperature=0.0, reasoning="none")
        ans = (r.get("content") or "").strip()
        tokens += (r.get("prompt_tokens") or 0) + (r.get("completion_tokens") or 0)
        cost += r.get("cost_usd") or 0.0
        k_used = k
        meta = r
        if "INSUFFICIENT" not in ans.upper():
            break
        if i < len(stages) - 1:
            escalated = True
    return ans, meta, k_used, tokens, escalated


def answer_confidence(qd, ranked, stages=(3, 8, 16), tau=60):
    """Confidence-triggered expansion: reader emits ANSWER + CONFIDENCE; expand
    while confidence < tau."""
    import re
    sessions, dates = qd["haystack_sessions"], qd["haystack_dates"]
    q, qdate = qd["question"], qd["question_date"]
    tokens = 0
    ans = ""
    k_used = stages[0]
    escalated = False
    meta = {}
    for i, k in enumerate(stages):
        idxs = sorted(ranked[:k])
        ctx = fmt_sessions(sessions, dates, idxs)
        msg = [{"role": "user", "content": CONF_PROMPT.format(ctx, qdate, q)}]
        r = explabs.chat(READER, msg, max_tokens=320, temperature=0.0, reasoning="none")
        raw = (r.get("content") or "").strip()
        tokens += (r.get("prompt_tokens") or 0) + (r.get("completion_tokens") or 0)
        m = re.search(r"CONFIDENCE:\s*(\d+)", raw)
        conf = int(m.group(1)) if m else 0
        ans = re.sub(r"\s*CONFIDENCE:\s*\d+\s*$", "", raw).replace("ANSWER:", "").strip()
        k_used = k
        meta = r
        if conf >= tau:
            break
        if i < len(stages) - 1:
            escalated = True
    return ans, meta, k_used, tokens, escalated


def sess_text(session, max_chars=None):
    parts = []
    for t in session:
        c = t["content"]
        if max_chars:
            c = c[:max_chars]
        parts.append(f"{t['role'].upper()}: {c}")
    return "\n".join(parts)


def fmt_sessions(sessions, dates, idxs):
    out = []
    for j in idxs:
        out.append(f"### Session {j} [{dates[j]}]\n{sess_text(sessions[j])}")
    return "\n\n".join(out)


def embed_sessions(sessions, mode="full"):
    texts = [sess_text(s, MAX_EMBED_CHARS) for s in sessions]
    return explabs.embed(texts, EMBED_MODEL)


def cosine_rank(qvec, svecs):
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))
    def norm(a):
        return sum(x * x for x in a) ** 0.5
    qn = norm(qvec)
    return [dot(qvec, v) / (qn * (norm(v) or 1)) for v in svecs]


def answer(q, question_date, context):
    msg = [{"role": "user", "content": PROMPT.format(context, question_date, q)}]
    r = explabs.chat(READER, msg, max_tokens=256, temperature=0.0, reasoning="none")
    return (r.get("content") or "").strip(), r


def build_all(qdata, systems):
    sessions = qdata["haystack_sessions"]
    dates = qdata["haystack_dates"]
    sids = qdata["haystack_session_ids"]
    n = len(sessions)
    q = qdata["question"]
    out = {}
    # BM25
    bm = BM25([sess_text(s, MAX_EMBED_CHARS) for s in sessions])
    bs = bm.score(q)
    if any(s.startswith("bm25") for s in systems) or any(s.startswith("hybrid") for s in systems) or "genesis" in systems:
        pass
    if any(s.startswith("dense") for s in systems) or any(s.startswith("hybrid") for s in systems) or "genesis" in systems or "adaptive" in systems or "confidence_adaptive" in systems:
        qv = explabs.embed([q], EMBED_MODEL)[0]
        sv = embed_sessions(sessions)
        ds = cosine_rank(qv, sv)
    else:
        ds = None
    for s in systems:
        if s == "full":
            idxs = list(range(n))
        elif s.startswith("bm25_"):
            k = int(s.split("_")[1])
            idxs = rank(bs)[:k]
            idxs = sorted(idxs)
        elif s.startswith("dense_"):
            k = int(s.split("_")[1])
            idxs = sorted(rank(ds)[:k])
        elif s.startswith("hybrid_"):
            k = int(s.split("_")[1])
            hs = hybrid(bs, ds, 0.5)
            idxs = sorted(rank(hs)[:k])
        elif s.startswith("temporal_"):
            k = int(s.split("_")[1])
            idxs = sorted(range(n - k, n))
        elif s == "genesis":
            hs = hybrid(bs, ds, 0.5)
            top = rank(hs)[:8]
            # Genesis ordering: chronological (date-aware) over retrieved evidence
            top_sorted = sorted(top, key=lambda i: dates[i])
            idxs = top_sorted
        elif s in ("adaptive", "confidence_adaptive"):
            hs = hybrid(bs, ds, 0.5)
            out[s] = (rank(hs), None)
            continue
        else:
            raise ValueError(s)
        ctx = fmt_sessions(sessions, dates, idxs)
        out[s] = (idxs, ctx)
    return out


def _process_one(qi, data, systems, out_lock, f):
    qd = data[qi]
    need = list(systems)
    if not need:
        return
    builds = build_all(qd, need)
    gold_ids = set(qd.get("answer_session_ids", []))
    for s in need:
        if s in ("adaptive", "confidence_adaptive"):
            ranked = builds[s][0]
            if s == "adaptive":
                ans, meta, k_used, tokens, esc = answer_adaptive(qd, ranked)
            else:
                ans, meta, k_used, tokens, esc = answer_confidence(qd, ranked)
            idxs_used = sorted(ranked[:k_used])
            rec = {"question_id": qd["question_id"], "system": s,
                   "question_type": qd["question_type"], "hypothesis": ans,
                   "prompt_tokens": tokens, "completion_tokens": meta.get("completion_tokens"),
                   "cost_usd": meta.get("cost_usd"), "cached": meta.get("cached"),
                   "n_sessions_used": k_used, "ctx_chars": None,
                   "escalated": esc,
                   "gold_in_ctx": int(bool(gold_ids & {qd["haystack_session_ids"][i] for i in idxs_used})),
                   "idx": qi}
        else:
            idxs_used, ctx = builds[s]
            ans, meta = answer(qd["question"], qd["question_date"], ctx)
            rec = {
                "question_id": qd["question_id"], "question_type": qd["question_type"],
                "system": s, "hypothesis": ans,
                "prompt_tokens": meta.get("prompt_tokens"),
                "completion_tokens": meta.get("completion_tokens"),
                "cost_usd": meta.get("cost_usd"), "cached": meta.get("cached"),
                "n_sessions_used": len(idxs_used),
                "ctx_chars": len(ctx),
                "gold_in_ctx": int(bool(gold_ids &
                                          {qd["haystack_session_ids"][i] for i in idxs_used})),
                "idx": qi,
            }
        line = json.dumps({k: rec.get(k) for k in ("question_id", "system", "n_sessions_used", "gold_in_ctx", "hypothesis")})[:300]
        with out_lock:
            print(line, flush=True)
            f.write(json.dumps(rec) + "\n")
            f.flush()


def run_split(split, systems, limit=None, out_path=None, workers=1):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    split_def = json.load(open(SPLIT))
    idxs = split_def[split]
    if limit:
        idxs = idxs[:limit]
    data = json.load(open(ROOT))
    out_path = out_path or f"results/raw/lmeval_{split}.jsonl"
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                r = json.loads(line)
                done.add((r["question_id"], r["system"]))
            except Exception:
                pass
    f = open(out_path, "a")
    lock = threading.Lock()
    # only process questions that still need at least one system
    todo = []
    for qi in idxs:
        qd = data[qi]
        need = [s for s in systems if (qd["question_id"], s) not in done]
        if need:
            todo.append((qi, need))
    if workers <= 1:
        for qi, need in todo:
            _process_one(qi, data, need, lock, f)
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(lambda t: _process_one(t[0], data, t[1], lock, f), todo))
    f.close()


if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "dev"
    systems = sys.argv[2].split(",") if len(sys.argv) > 2 else ["full", "bm25_5", "dense_5", "hybrid_5", "temporal_5", "genesis"]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    workers = int(os.environ.get("WORKERS", "1"))
    run_split(split, systems, limit=limit, workers=workers)
