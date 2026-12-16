"""Matched conv-42 baselines: dense v7 vs hybrid vs standard RAG.

Reads the MemoryBench reports; no network.  Same 20 questions, reader, judge,
prompts, searchLimit=30.
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT.parent / "memorybench" / "data" / "runs"
OUT = Path(__file__).resolve().parent
ARMS = {
    "genesis7_dense": "mb-p11-indep-conv42b",
    "genesis_c_hybrid": "mb-p12-conv42-hybrid",
    "rag": "mb-p12-conv42-rag",
}


def load(run):
    candidates = [OUT / "memorybench" / "runs" / run / "report_summary.json",
                  RUNS / run / "report.json"]
    for path in candidates:
        if path.exists():
            r = json.load(open(path))
            return r, {e["questionId"]: int(e["score"]) for e in r["evaluations"]}
    raise FileNotFoundError(run)


def sign_p(w, l):
    n = w + l
    if n == 0:
        return 1.0
    probs = [math.comb(n, i) / 2**n for i in range(n + 1)]
    return min(1.0, sum(p for p in probs if p <= probs[w] + 1e-15))


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 3), round(c + h, 3)]


reports, scores = {}, {}
for name, run in ARMS.items():
    reports[name], scores[name] = load(run)

names = list(ARMS)
out = {"questions": 20, "arms": {}, "pairwise": {}}
for name in names:
    r = reports[name]
    out["arms"][name] = {
        "run_id": ARMS[name],
        "correct": r["summary"]["correctCount"],
        "accuracy": r["summary"]["accuracy"],
        "wilson95": wilson(r["summary"]["correctCount"], 20),
        "avg_context_tokens": r["tokens"]["avgContextTokens"],
        "mean_search_ms": r["memscoreComponents"]["latencyMs"],
        "by_type": {k: {"correct": v["correct"], "total": v["total"]}
                    for k, v in r["byQuestionType"].items()},
        "misses": [q for q, v in scores[name].items() if not v],
    }
for i, a in enumerate(names):
    for b in names[i + 1:]:
        w = sum(1 for q in scores[a] if scores[a][q] and not scores[b][q])
        l = sum(1 for q in scores[a] if not scores[a][q] and scores[b][q])
        out["pairwise"][f"{a}_vs_{b}"] = {
            "wins_a": w, "losses_a": l, "ties": 20 - w - l,
            "sign_p": round(sign_p(w, l), 4),
        }

json.dump(out, open(OUT / "conv42_baselines.json", "w"), indent=2)
print(json.dumps(out, indent=2))
