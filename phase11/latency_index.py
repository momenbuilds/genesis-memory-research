"""Offline latency/index study for Genesis v7 (Phase 11).

No network and no paid calls: vectors and query embeddings are read from the
existing content-addressed embedding cache.  The script reports

  * retrieval quality of the same dense-only top-30 architecture under two
    matched embedding providers (text-embedding-3-small / -large);
  * index-only latency (cosine scan + top-k) with persistent float32 storage;
  * storage size and cold-load time.

Actual embedding-network latency is taken from the archived MemoryBench runs;
the local 70--145 ms reference is the self-hosted Supermemory store measured in
Phase 10 (its bge embeddings run locally, but that is a different architecture).
"""
import json, math, os, re, sys, tempfile, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.llm import cache

MEMBENCH = ROOT.parent / "memorybench" / "data" / "benchmarks" / "locomo" / "locomo10.json"
OUT = Path(__file__).resolve().parent
MODELS = ("text-embedding-3-small", "text-embedding-3-large")
KS = (5, 10, 20, 30, 60)


def session_date(conv, n):
    m = re.search(r"(\d+)\s+(\w+),?\s*(\d{4})", conv.get(f"session_{n}_date_time", ""))
    if not m:
        return ""
    months = ["january", "february", "march", "april", "may", "june", "july",
              "august", "september", "october", "november", "december"]
    mm = next((i + 1 for i, x in enumerate(months) if x.startswith(m.group(2).lower())), 1)
    return f"{m.group(3)}-{mm:02d}-{int(m.group(1)):02d}"


def gold_turns(qa):
    out = []
    for e in (qa.get("evidence") or []):
        m = re.match(r"D(\d+):(\d+)", e)
        if m:
            out.append((int(m.group(1)), int(m.group(2)) - 1))
    return out


def vectors(model, texts):
    got = [cache.get("embed:" + model, t) for t in texts]
    missing = [i for i, v in enumerate(got) if v is None]
    if missing:
        raise SystemExit(
            f"{model}: {len(missing)}/{len(texts)} vectors are not cached; "
            "refusing to call the paid API in this offline study"
        )
    return np.asarray(got, dtype=np.float32)


def build():
    data = json.load(open(MEMBENCH))
    item = next(x for x in data if x["sample_id"] == "conv-26")
    conv = item["conversation"]
    turns = []
    for s in range(1, 40):
        msgs = conv.get(f"session_{s}") or []
        for j, m in enumerate(msgs):
            turns.append({
                "s": s, "j": j, "key": (s, j),
                "text": f"[{session_date(conv, s)}] {m.get('speaker')}: {m.get('text', '')}",
            })
    qs = item["qa"][:20]
    return turns, qs


def evaluate(ranks, qs, only_multihop=False):
    idx = [i for i, q in enumerate(qs) if not only_multihop or q.get("category") == 1]
    key_to_i = {t["key"]: i for i, t in enumerate(TURNS)}
    rec = {k: [0, 0] for k in KS}
    mrr = []
    allcov = 0
    n = 0
    for i in idx:
        gold = [g for g in gold_turns(qs[i]) if g in key_to_i]
        if not gold:
            continue
        n += 1
        gset = {key_to_i[g] for g in gold}
        rk = ranks[i]
        for k in KS:
            rec[k][0] += len(gset & set(rk[:k]))
            rec[k][1] += len(gset)
        first = next((j + 1 for j, x in enumerate(rk) if x in gset), None)
        if first:
            mrr.append(1.0 / first)
        allcov += int(gset <= set(rk[:30]))
    return {
        "n": n,
        "recall": {k: round(v[0] / max(1, v[1]), 3) for k, v in rec.items()},
        "mrr": round(sum(mrr) / max(1, len(mrr)), 3),
        "all_gold_at_30": allcov,
    }


def main():
    global TURNS
    TURNS, QS = build()
    texts = [t["text"] for t in TURNS]
    qtexts = [q["question"] for q in QS]
    qidx = {q["question"]: i for i, q in enumerate(QS)}
    out = {"turns": len(TURNS), "questions": len(QS), "models": {}}

    with tempfile.TemporaryDirectory() as td:
        for model in MODELS:
            T = vectors(model, texts)
            Q = vectors(model, qtexts)
            Tn = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
            Qn = Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-12)

            path = Path(td) / f"conv26_{model.replace('-', '_')}.npy"
            t0 = time.perf_counter()
            np.save(path, Tn)
            save_ms = (time.perf_counter() - t0) * 1000
            t0 = time.perf_counter()
            loaded = np.load(path)
            load_ms = (time.perf_counter() - t0) * 1000

            ranks = []
            lat = []
            for qv in Qn:
                t0 = time.perf_counter_ns()
                scores = loaded @ qv
                top = np.argpartition(-scores, 29)[:30]
                top = top[np.argsort(-scores[top])]
                lat.append((time.perf_counter_ns() - t0) / 1e6)
                # Full order only for MRR/all-gold; the timed path is top-30.
                ranks.append(np.argsort(-scores).tolist())

            lat = np.asarray(lat)
            out["models"][model] = {
                "dim": int(T.shape[1]),
                "stored_mib": round(path.stat().st_size / 2**20, 2),
                "save_ms": round(save_ms, 3),
                "cold_load_ms": round(load_ms, 3),
                "index_only_ms": {
                    "mean": round(float(lat.mean()), 4),
                    "median": round(float(np.median(lat)), 4),
                    "p95": round(float(np.percentile(lat, 95)), 4),
                    "max": round(float(lat.max()), 4),
                },
                "all_20": evaluate(ranks, QS),
                "multi_hop": evaluate(ranks, QS, True),
            }
            out["models"][model]["_query_order"] = qtexts

    # Compare with the measured end-to-end search latencies.
    out["reference"] = {
        "genesis7_membench_search_ms": {"dev": 3990, "reserved": 3007},
        "supermemory_local_search_ms": {"dev": 145, "reserved": 70},
        "note": "Genesis search includes the remote text-embedding query call; "
                "the index-only numbers above exclude it. Supermemory's local "
                "bge search is a different store/architecture, shown for context.",
    }
    json.dump(out, open(OUT / "latency_index.json", "w"), indent=2)
    print(json.dumps({m: {k: v for k, v in d.items() if k != "_query_order"}
                      for m, d in out["models"].items()}, indent=2))


if __name__ == "__main__":
    main()
