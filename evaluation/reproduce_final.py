"""Offline reproduction of the final 200-question statistics from archived rows."""
import json, math, random, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parent
INP = json.loads((ROOT / "results/final_inputs.json").read_text())
REF = json.loads((ROOT / "results/final_results.json").read_text())

def sign_p(w, l):
    n = w + l
    if n == 0: return 1.0
    probs = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in probs if p <= probs[w] + 1e-15))

def run_summary(rows):
    n = len(rows); ok = sum(r["score"] for r in rows)
    return {"n": n, "correct": ok, "accuracy": round(ok / n, 4),
            "avg_context_tokens": round(statistics.mean(r["context_tokens"] for r in rows), 1),
            "avg_search_ms": round(statistics.mean(r["search_ms"] for r in rows), 1),
            "avg_answer_ms": round(statistics.mean(r["answer_ms"] for r in rows), 1),
            "avg_total_ms": round(statistics.mean(r["total_ms"] for r in rows), 1)}

def paired(a, b, seed=31415, draws=10000):
    A = {r["questionId"]: r for r in a}; B = {r["questionId"]: r for r in b}
    qs = sorted(set(A) & set(B))
    w = sum(1 for q in qs if A[q]["score"] and not B[q]["score"])
    l = sum(1 for q in qs if not A[q]["score"] and B[q]["score"])
    diffs = {q: A[q]["score"] - B[q]["score"] for q in qs}
    convs = sorted({A[q]["conv"] for q in qs}); rng = random.Random(seed); boot = []
    for _ in range(draws):
        pick = [rng.choice(convs) for _ in convs]; vals = []
        for c in pick:
            vals += [diffs[q] for q in qs if A[q]["conv"] == c]
        boot.append(sum(vals) / len(vals))
    boot.sort()
    return {"n": len(qs), "wins_a": w, "losses_a": l, "ties": len(qs) - w - l,
            "sign_p": round(sign_p(w, l), 4),
            "acc_diff_a_minus_b": round(sum(diffs.values()) / len(qs), 4),
            "conv_bootstrap95": [round(boot[int(0.025 * draws)], 4), round(boot[int(0.975 * draws) - 1], 4)],
            "seed": seed, "draws": draws}

g = INP["systems"]["genesis7"]["rows"]; s = INP["systems"]["supermemory"]["rows"]
out = {"systems": {"genesis7": run_summary(g), "supermemory": run_summary(s)},
       "paired": paired(g, s)}
assert out["paired"] == REF["paired"], (out["paired"], REF["paired"])
for k in out["systems"]:
    ref = REF["systems"][k]
    for field, val in out["systems"][k].items():
        assert ref[field] == val, (k, field, ref[field], val)
print(json.dumps(out, indent=1))
print("FINAL_STATS_REPRODUCED_OK")
