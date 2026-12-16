"""Analyze the six-conversation frozen protocol (v7 dense vs compact hybrid)."""
import json, math, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT.parent / "memorybench" / "data" / "runs"
OUT = Path(__file__).resolve().parent
CONVS = ["conv-43", "conv-44", "conv-47", "conv-48", "conv-49", "conv-50"]
ARMS = {
    "genesis7": lambda c: f"mb-p13-{c}-genesis7",
    "genesis_c": lambda c: f"mb-p13-{c}-genesis_c2" if c == "conv-50" else f"mb-p13-{c}-genesis_c",
    "rag": lambda c: f"mb-p13-{c}-rag",
}


def load(run):
    for p in (OUT / "runs" / run / "report_summary.json", RUNS / run / "report.json"):
        if p.exists():
            return json.load(open(p))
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


out = {"conversations": {}, "systems": {}, "paired": {}}
scores = {a: {} for a in ARMS}
for conv in CONVS:
    out["conversations"][conv] = {}
    for arm, fn in ARMS.items():
        try:
            r = load(fn(conv))
        except FileNotFoundError:
            continue
        s = {e["questionId"]: int(e["score"]) for e in r["evaluations"]}
        scores[arm].update({f"{conv}:{q}": v for q, v in s.items()})
        out["conversations"][conv][arm] = {
            "run_id": fn(conv), "correct": r["summary"]["correctCount"], "n": r["summary"]["totalQuestions"],
            "accuracy": r["summary"]["accuracy"], "avg_context_tokens": r["tokens"]["avgContextTokens"],
            "mean_search_ms": r["memscoreComponents"]["latencyMs"],
            "by_type": {k: {"correct": v["correct"], "total": v["total"]} for k, v in r["byQuestionType"].items()},
        }
for arm in ARMS:
    present = [c for c in CONVS if arm in out["conversations"][c]]
    vals = [out["conversations"][c][arm]["correct"] for c in present]
    out["systems"][arm] = {
        "correct": sum(vals), "n": 20 * len(vals), "accuracy": round(sum(vals) / (20 * len(vals)), 3) if vals else 0,
        "per_conversation": vals, "mean_of_conversation_accuracies": round(statistics.mean(v / 20 for v in vals), 3),
        "wilson95": wilson(sum(vals), 20 * len(vals)) if vals else None,
        "avg_context_tokens": round(statistics.mean(out["conversations"][c][arm]["avg_context_tokens"] for c in present), 1) if vals else None,
        "mean_search_ms": round(statistics.mean(out["conversations"][c][arm]["mean_search_ms"] for c in present), 1) if vals else None,
    }
for b in ("genesis_c", "rag"):
    a = "genesis7"
    common = [q for q in scores[a] if q in scores[b]]
    w = sum(1 for q in common if scores[a][q] and not scores[b][q])
    l = sum(1 for q in common if not scores[a][q] and scores[b][q])
    out["paired"][f"{a}_vs_{b}"] = {"wins_a": w, "losses_a": l, "ties": len(common) - w - l, "sign_p": round(sign_p(w, l), 4)}
json.dump(out, open(OUT / "frozen_results.json", "w"), indent=2)
print(json.dumps(out["systems"], indent=2))
print(out["paired"])
for c in CONVS:
    print(c, {a: out["conversations"][c][a]["correct"] for a in ARMS})
