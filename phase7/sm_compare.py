"""Supermemory self-hosted arm on the frozen Phase-7 LoCoMo temporal pilot.

Uses the official self-hosted Supermemory engine (server v0.0.9, local
bge-base-en-v1.5 embeddings, LLM via the Experiential Labs endpoint through
phase7/sm_proxy.py for accounting). Ingests one document per session into a
per-conversation namespace, waits for extraction, then for each of the same 18
frozen timestamped questions calls the documented /search endpoint and answers
with the SAME reader prompt and binary judge as phase7/qa.py. The engine is the
real Supermemory local binary, not an imitation.
"""
import json, os, re, sys, time, hashlib
from pathlib import Path
import urllib.request
from phase7.pilot import data, raw, P, W
from src.llm import explabs, cache

explabs.BUDGET_USD = float(os.environ.get("GENESIS_BUDGET_USD", "5.0"))
import phase7.pilot as _pilot
explabs._post = _pilot.orig  # use the project cap ($5), not the pilot's local $2.01 wrapper

BASE = os.environ.get("SM_BASE", "http://localhost:6767")
MODEL = "deepseek-v4.1-flash-1214-uncensored"


def _key():
    k = os.environ.get("SM_API_KEY")
    if k:
        return k
    txt = open("/tmp/sm.log", errors="ignore").read()
    m = re.findall(r"sm_[A-Za-z0-9_-]+", txt)
    if not m:
        raise RuntimeError("no sm key in log")
    return m[-1]


def post(path, payload):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + _key(),
                 "Content-Type": "application/json",
                 "User-Agent": "genesis-sm-compare/1.0"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def list_docs(ns):
    return post(f"/ns/{ns}/list/documents?limit=100", {})


def ingest(i, d):
    ns = f"locomo{i}"
    docs = []
    for s, day, turns in raw(d):
        content = f"Chat session on {day}.\n" + "\n".join(turns.values())
        docs.append({"id": f"session_{s}", "content": content, "date": day})
    try:
        got = list_docs(ns).get("documents", [])
    except Exception:
        got = []
    if len(got) >= len(docs):
        return ns, len(docs), "already"
    r = post(f"/ns/{ns}/document/batch", {"documents": docs})
    return ns, len(docs), r


def wait_done(ns, want, timeout=900):
    t0 = time.time()
    last = 0
    while time.time() - t0 < timeout:
        try:
            docs = list_docs(ns).get("documents", [])
        except Exception:
            time.sleep(4); continue
        st = [((x.get("system") or {}).get("status")) for x in docs]
        done = sum(1 for s in st if s == "done")
        if len(docs) >= want and done >= want:
            return done, len(docs), st.count("failed")
        if done != last:
            print(f"  [{ns}] done {done}/{want}", flush=True)
            last = done
        time.sleep(4)
    return done, len(docs), st.count("failed")


def chat(msg, n):
    r = explabs.chat(MODEL, [{"role": "user", "content": msg}],
                     max_tokens=n, temperature=0.0, reasoning="none")
    return (r["content"] or "").strip(), dict(
        pt=r["prompt_tokens"], ct=r["completion_tokens"],
        finish=r["finish_reason"], cached=r["cached"], usd=r["cost_usd"])


def run_question(i, j, q, ns):
    path = P / f"sm_qa_{i}_{j}.json"
    if path.exists():
        return
    query = q["question"]
    t0 = time.time()
    res = post(f"/ns/{ns}/search", {"query": query, "limit": 10})
    search_ms = int((time.time() - t0) * 1000)
    items = res.get("results", [])
    seen, lines = set(), []
    for r in items:
        t = r.get("memory") or r.get("chunk") or ""
        if t and t not in seen:
            seen.add(t)
            lines.append("- " + t[:1200])
    ctx = "\n".join(lines)
    a, u = chat("Answer from dated dialogue. Extract relevant evidence and reason step by step, "
                "resolving relative dates against each chat date. End with FINAL: and a concise "
                "answer. If missing, say UNKNOWN.\n" + ctx + "\nQuestion: " + query, 256)
    a = a.split("FINAL:")[-1].strip()
    zero = dict(pt=0, ct=0, usd=0.)
    if a in ("?", "UNKNOWN", ""):
        yes, judge = False, zero
    else:
        v, judge = chat("Grade a temporal answer. Accept equivalent dates or wording, reject "
                        "unsupported precision, incorrect dates or missing answers. Respond "
                        "YES or NO only.\n" + json.dumps([query, str(q["answer"]), a]), 8)
        yes = v.upper().strip(".").startswith("YES")
    evidence = set(q.get("evidence", []))
    row = dict(conv=i, index=j, revision=None, arm="supermemory",
               n_results=len(items), search_ms=search_ms,
               context_chars=len(ctx),
               ok=int(yes), usage=u, judge=judge, digest=hashlib.sha256(a.encode()).hexdigest(),
               answer=a)
    with path.open("x") as f:
        json.dump(row, f)
    print(f"  q{i}.{j} ok={int(yes)} n={len(items)} chars={len(ctx)} pt={u['pt']}", flush=True)


if __name__ == "__main__":
    only = int(sys.argv[1]) if len(sys.argv) > 1 else None
    for i, d in enumerate(data()):
        if only is not None and i != only:
            continue
        ledger0 = cache.ledger_total()["cost_usd"]
        ns, n, r = ingest(i, d)
        print(f"conv {i}: ns={ns} sessions={n} ingest={str(r)[:80]}", flush=True)
        done, nd, failed = wait_done(ns, n)
        print(f"conv {i}: processed {done}/{nd} failed={failed} ledger_delta={cache.ledger_total()['cost_usd']-ledger0:.4f}", flush=True)
        qs = [(j, q) for j, q in enumerate(d["qa"])
              if q["category"] == 2 and q["question"].lower().startswith("when")][:6]
        for j, q in qs:
            run_question(i, j, q, ns)
        print(f"conv {i}: done, ledger={cache.ledger_total()['cost_usd']:.4f}", flush=True)
    print("ALL DONE", flush=True)
