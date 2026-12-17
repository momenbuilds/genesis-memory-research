"""Offline analysis for the final evaluation all-ten-conversation comparison.

Reads only completed MemoryBench run records (data/runs/*/report.json and
checkpoint.json) and the ledger snapshots written by run_eval.py.  No paid
calls.  List/count uses the prior audit question-only definition so it cannot be
redefined after seeing results.
"""
import json, math, random, re, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT.parent / "memorybench/data/runs"
OUT = Path(__file__).resolve().parent / "results"
CONVS = ["conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44",
         "conv-47", "conv-48", "conv-49", "conv-50"]


def is_list_count(q):
    ql = q.lower()
    return bool(re.match(r"^(what|which|how many)", ql) and
                (re.search(r"how many", ql) or
                 re.search(r"\b(items|places|activities|events|causes|hobbies|"
                           r"games|foods|desserts|states|countries|locations|"
                           r"sports|classes|groups|things|kinds)\b", ql)))


def sign_p(w, l):
    n = w + l
    if n == 0:
        return 1.0
    probs = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in probs if p <= probs[w] + 1e-15))


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def load_run(run_id):
    d = RUNS / run_id
    rp, cp = d / "report.json", d / "checkpoint.json"
    if not rp.exists() or not cp.exists():
        return None
    report = json.load(open(rp))
    cpj = json.load(open(cp))
    qmeta = cpj.get("questions", {})
    rows = []
    for e in report.get("evaluations", []):
        qid = e["questionId"]
        q = qmeta.get(qid, {})
        ans = (q.get("phases") or {}).get("answer", {})
        rows.append({
            "questionId": qid, "conv": qid.split("-q")[0],
            "type": e.get("questionType"), "question": e.get("question", ""),
            "groundTruth": e.get("groundTruth", ""),
            "score": int(e.get("score", 0)),
            "list_count": is_list_count(e.get("question", "")),
            "context_tokens": ans.get("contextTokens"),
            "prompt_tokens": ans.get("promptTokens"),
            "search_ms": e.get("searchDurationMs"),
            "answer_ms": e.get("answerDurationMs"),
            "total_ms": e.get("totalDurationMs"),
            "hit": (e.get("retrievalMetrics") or {}).get("hitAtK"),
        })
    return {"run_id": run_id, "provider": report.get("provider"),
            "summary": report.get("summary"), "tokens": report.get("tokens"),
            "latency": report.get("latency"), "rows": rows}


def summarize(run):
    rows = run["rows"]
    n = len(rows)
    ok = sum(r["score"] for r in rows)
    by_type = {}
    for t in sorted({r["type"] for r in rows}):
        rr = [r for r in rows if r["type"] == t]
        by_type[t] = {"n": len(rr), "correct": sum(r["score"] for r in rr),
                      "accuracy": round(sum(r["score"] for r in rr) / len(rr), 4)}
    lc = [r for r in rows if r["list_count"]]
    def mean(key, rr=rows):
        vals = [r[key] for r in rr if r.get(key) is not None]
        return round(statistics.mean(vals), 1) if vals else None
    per_conv = {}
    for c in CONVS:
        rr = [r for r in rows if r["conv"] == c]
        if rr:
            per_conv[c] = {"n": len(rr), "correct": sum(r["score"] for r in rr),
                           "accuracy": round(sum(r["score"] for r in rr) / len(rr), 4)}
    return {
        "run_id": run["run_id"], "provider": run["provider"], "n": n,
        "correct": ok, "accuracy": round(ok / n, 4) if n else None,
        "wilson95": wilson(ok, n),
        "by_type": by_type,
        "list_count": {"n": len(lc), "correct": sum(r["score"] for r in lc),
                       "accuracy": round(sum(r["score"] for r in lc) / len(lc), 4) if lc else None},
        "avg_context_tokens": mean("context_tokens"),
        "avg_search_ms": mean("search_ms"),
        "avg_answer_ms": mean("answer_ms"),
        "avg_total_ms": mean("total_ms"),
        "report_tokens": run["tokens"],
        "report_latency": {k: {"mean": v.get("mean"), "median": v.get("median"),
                               "p95": v.get("p95")}
                           for k, v in (run["latency"] or {}).items() if isinstance(v, dict)},
        "per_conversation": per_conv,
    }


def paired(a, b, seed=31415, draws=10000):
    ra = {r["questionId"]: r for r in a["rows"]}
    rb = {r["questionId"]: r for r in b["rows"]}
    common = sorted(set(ra) & set(rb))
    w = sum(1 for q in common if ra[q]["score"] and not rb[q]["score"])
    l = sum(1 for q in common if not ra[q]["score"] and rb[q]["score"])
    diffs = {q: ra[q]["score"] - rb[q]["score"] for q in common}
    rng = random.Random(seed)
    convs = sorted({ra[q]["conv"] for q in common})
    boot = []
    for _ in range(draws):
        pick = [rng.choice(convs) for _ in convs]
        vals = []
        for c in pick:
            qs = [q for q in common if ra[q]["conv"] == c]
            vals.extend(diffs[q] for q in qs)
        boot.append(sum(vals) / len(vals))
    boot.sort()
    lo = boot[int(0.025 * draws)]
    hi = boot[int(0.975 * draws) - 1]
    return {"n": len(common), "wins_a": w, "losses_a": l,
            "ties": len(common) - w - l, "sign_p": round(sign_p(w, l), 4),
            "acc_diff_a_minus_b": round(sum(diffs.values()) / len(common), 4),
            "conv_bootstrap95": [round(lo, 4), round(hi, 4)],
            "seed": seed, "draws": draws}


if __name__ == "__main__":
    runs = {name: load_run(rid) for name, rid in {
        "genesis7": "mb-p18-all20-genesis7",
        "supermemory": "mb-p18-all20-supermemory_existing",
    }.items()}
    out = {"systems": {}, "paired": {}}
    for k, r in runs.items():
        if r:
            out["systems"][k] = summarize(r)
    if runs["genesis7"] and runs["supermemory"]:
        out["paired"] = paired(runs["genesis7"], runs["supermemory"])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "final_results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:4000])
