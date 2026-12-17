"""Generate the simple benchmark result charts from archived final rows."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
D = json.loads((ROOT / "evaluation/results/final_results.json").read_text())
G, S = D["systems"]["genesis7"], D["systems"]["supermemory"]

GEN = "#14665C"
SM = "#9A6B3F"
INK = "#111827"
MUTED = "#4B5563"
GRID = "#E5E7EB"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#9CA3AF",
    "axes.linewidth": 0.8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "svg.fonttype": "none",
})

# 1) Accuracy by subset
groups = [
    ("Overall", (G["correct"], G["n"]), (S["correct"], S["n"]), "p = 0.424"),
    ("Multi-hop", (G["by_type"]["multi-hop"]["correct"], G["by_type"]["multi-hop"]["n"]),
     (S["by_type"]["multi-hop"]["correct"], S["by_type"]["multi-hop"]["n"]), "p = 0.648"),
    ("Temporal", (G["by_type"]["temporal"]["correct"], G["by_type"]["temporal"]["n"]),
     (S["by_type"]["temporal"]["correct"], S["by_type"]["temporal"]["n"]), "p = 1.000"),
    ("Open-domain", (G["by_type"]["open-domain"]["correct"], G["by_type"]["open-domain"]["n"]),
     (S["by_type"]["open-domain"]["correct"], S["by_type"]["open-domain"]["n"]), "p = 0.625"),
    ("List / count", (G["list_count"]["correct"], G["list_count"]["n"]),
     (S["list_count"]["correct"], S["list_count"]["n"]), "p = 0.688"),
]
fig, ax = plt.subplots(figsize=(11, 5.4), dpi=160)
fig.patch.set_facecolor("white")
ys = list(range(len(groups)))[::-1]
h = 0.32
for i, (name, g, s, p) in enumerate(groups):
    y = ys[i]
    gv, sv = 100 * g[0] / g[1], 100 * s[0] / s[1]
    ax.barh(y + h/2, gv, height=h, color=GEN, label="Genesis v7" if i == 0 else None)
    ax.barh(y - h/2, sv, height=h, color=SM, label="Supermemory" if i == 0 else None)
    ax.text(gv + 1.5, y + h/2, f"{g[0]}/{g[1]} · {gv:.1f}%", va="center", fontsize=9.4, color=INK)
    ax.text(sv + 1.5, y - h/2, f"{s[0]}/{s[1]} · {sv:.1f}%", va="center", fontsize=9.4, color=INK)
    ax.text(103, y, p, va="center", ha="center", fontsize=8.8, color=MUTED)
ax.set_yticks(ys)
ax.set_yticklabels([g[0] for g in groups], fontsize=10.5, color=INK)
ax.set_xlim(0, 112)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=9)
ax.xaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.set_title("Final benchmark accuracy", loc="left", fontsize=17, fontweight="bold", pad=26)
ax.text(0, 1.045, "LoCoMo · all 10 conversations · 200 questions (first 20 per conversation) · same reader, judge, prompts and top-30 retrieval",
        transform=ax.transAxes, fontsize=9.4, color=MUTED)
ax.text(103, 4.78, "paired", ha="center", fontsize=8.5, color=MUTED, fontweight="bold")
ax.legend(loc="lower right", frameon=False, fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.005))
for spine in ("top", "right", "left"):
    ax.spines[spine].set_visible(False)
fig.text(0.015, 0.025, "Paired questions: 10 Genesis wins · 15 Supermemory wins · 175 ties · exact sign p = 0.424 · conversation-cluster bootstrap 95% CI [−5.0, 0.0] pp.  Verdict: statistical tie on accuracy.",
         fontsize=8.8, color=MUTED)
fig.tight_layout(rect=[0, 0.055, 1, 1])
for ext in ("svg", "pdf"):
    fig.savefig(ASSETS / f"benchmark_accuracy.{ext}", bbox_inches="tight", facecolor="white")
plt.close(fig)

# 2) Benchmark cost and context profile
fig, axes = plt.subplots(2, 2, figsize=(11, 6.0), dpi=160)
fig.patch.set_facecolor("white")
panels = [
    ("Context per question", "tokens sent to the reader", G["avg_context_tokens"], S["avg_context_tokens"], "1,605", "2,636", "−39.1% with Genesis"),
    ("Mean search latency", "retrieval time per question", G["avg_search_ms"] / 1000, S["avg_search_ms"] / 1000, "1.79 s", "0.87 s", "local embeddings are faster"),
    ("Query cost per question", "reader + judge + embeddings", 0.00388, 0.00391, "$0.00388", "$0.00391", "essentially identical"),
    ("Store build cost", "measured new 203 documents", 0.0, 7.93, "≈ $0", "$7.93", "LLM extraction on Supermemory"),
]
for ax, (title, sub, gv, sv, gl, sl, note) in zip(axes.flat, panels):
    vals = [gv, sv]
    bars = ax.bar([0, 1], vals, width=0.52, color=[GEN, SM])
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Genesis v7", "Supermemory"], fontsize=9.2, color=INK)
    ax.set_yticks([])
    ax.set_ylim(0, max(vals) * 1.36 if max(vals) > 0 else 1)
    ax.set_title(title, loc="left", fontsize=12.2, fontweight="bold", pad=16)
    ax.text(0, 1.03, sub, transform=ax.transAxes, fontsize=8.2, color=MUTED)
    for i, (b, lab) in enumerate(zip(bars, [gl, sl])):
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + max(vals)*0.035, lab,
                ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=INK)
    ax.text(0.5, 0.84, note, transform=ax.transAxes, ha="center", fontsize=8.2, color=MUTED)
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=6)
fig.suptitle("Final benchmark cost and context profile", x=0.02, y=1.01, ha="left", fontsize=17, fontweight="bold")
fig.text(0.02, 0.965, "LoCoMo · 200 questions · matched reader and judge · ledger-recorded experimental costs", fontsize=9.2, color=MUTED)
fig.tight_layout(rect=[0, 0.03, 1, 0.94], h_pad=2.3, w_pad=2.2)
fig.text(0.02, 0.012, "Costs: Genesis query $0.7761 and Supermemory $0.7826 for 200 questions; Supermemory LLM extraction $7.9272 for 203 newly submitted documents; Genesis extraction $0 (raw turns).",
         fontsize=8.3, color=MUTED)
for ext in ("svg", "pdf"):
    fig.savefig(ASSETS / f"benchmark_costs.{ext}", bbox_inches="tight", facecolor="white")
plt.close(fig)
print("wrote assets/benchmark_accuracy.{svg,pdf} and assets/benchmark_costs.{svg,pdf}")
