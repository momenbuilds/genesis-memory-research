"""Phase 4 figures from the LongMemEval summary JSON.

Run with the plotting interpreter that has matplotlib:
  .genesis-cache/env/bin/python -m experiments.scripts.figures_phase4 [split]
Writes PNGs to results/figures/.
"""
import json
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

split = sys.argv[1] if len(sys.argv) > 1 else "heldout"
summ = json.load(open(f"results/statistics/lmeval_{split}_summary.json"))
names = list(summ)
acc = [summ[n]["acc"] for n in names]
tok = [summ[n]["mean_prompt_tokens"] for n in names]
sess = [summ[n]["mean_sessions"] for n in names]

# 1) accuracy bar
order = sorted(range(len(names)), key=lambda i: acc[i])
plt.figure(figsize=(9, 4.5))
plt.barh([names[i] for i in order], [acc[i] for i in order], color="#4c72b0")
for i, j in enumerate(order):
    plt.text(acc[j] + 0.005, i, f"{acc[j]:.2f}", va="center", fontsize=8)
plt.xlim(0, 1.05)
plt.xlabel("accuracy (judge, held-out)")
plt.title(f"LongMemEval-S {split}: accuracy by system")
plt.tight_layout()
plt.savefig(f"results/figures/lmeval_{split}_accuracy.png", dpi=160)
plt.close()

# 2) accuracy vs mean prompt tokens (Pareto)
plt.figure(figsize=(8, 5))
for n, a, t, s in zip(names, acc, tok, sess):
    plt.scatter(t, a, s=40)
    plt.annotate(n, (t, a), textcoords="offset points", xytext=(4, 4), fontsize=8)
plt.xscale("log")
plt.xlabel("mean prompt tokens per question (log)")
plt.ylabel("accuracy")
plt.title(f"LongMemEval-S {split}: accuracy vs context cost")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(f"results/figures/lmeval_{split}_pareto.png", dpi=160)
plt.close()

# 3) per-type grouped bars
types = sorted({t for n in names for t in summ[n].get("by_type", {})})
plt.figure(figsize=(11, 4.5))
w = 0.8 / max(1, len(names))
for idx, n in enumerate(names):
    vals = [summ[n].get("by_type", {}).get(t, 0) for t in types]
    plt.bar([i + idx * w for i in range(len(types))], vals, width=w, label=n)
plt.xticks([i + 0.4 for i in range(len(types))], types, rotation=20)
plt.ylim(0, 1.05)
plt.ylabel("accuracy")
plt.title(f"LongMemEval-S {split}: accuracy by question type")
plt.legend(fontsize=7, ncol=3)
plt.tight_layout()
plt.savefig(f"results/figures/lmeval_{split}_by_type.png", dpi=160)
plt.close()
print("wrote figures for", split)
