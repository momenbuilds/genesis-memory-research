import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
# 1) accuracy vs context tokens (MemoryBench runs)
mb = {
 "rag (chunked) dev": (5435, 0.50), "genesis (hybrid+JSON) dev": (6366, 0.70),
 "genesis_c (compact) dev": (1607, 0.70), "genesis6 (select+compact) dev": (1632, 0.70),
 "genesis7 (dense+compact) dev": (1614, 0.90),
 "genesis reserved": (6421, 0.80), "genesis6 reserved": (1640, 0.75),
 "genesis7 reserved": (1728, 0.90),
}
plt.figure(figsize=(8.5, 5))
for k, (x, y) in mb.items():
    plt.scatter(x, y, s=55)
    plt.annotate(k, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=8)
plt.xscale("log"); plt.xlabel("mean reader context tokens (log)"); plt.ylabel("accuracy")
plt.title("MemoryBench LoCoMo (20 dev / 20 reserved): accuracy vs context cost")
plt.grid(alpha=.3); plt.tight_layout(); plt.savefig("phase9/fig1_accuracy_vs_tokens.png", dpi=160); plt.close()
# 2) ablation bars
labels=["genesis\nhybrid+JSON","genesis_c\ncompact","genesis6\nsel+compact","genesis7\ndense+compact"]
dev=[0.70,0.70,0.70,0.90]; res=[0.80,None,0.75,0.90]
import numpy as np
x=np.arange(4); w=0.38
plt.figure(figsize=(8,4.5))
plt.bar(x-w/2, dev, w, label="dev 20")
plt.bar(x+w/2, [r if r is not None else 0 for r in res], w, label="reserved 20")
plt.xticks(x, labels, fontsize=8); plt.ylim(0,1.05); plt.ylabel("accuracy")
plt.title("Formatting / selection / retrieval ablation")
plt.legend(); plt.tight_layout(); plt.savefig("phase9/fig2_ablation.png", dpi=160); plt.close()
# 3) reasoning diagnostics
rows=[json.loads(l) for l in open("phase9/reason_diag.jsonl")]
def acc(pred, name):
    xs=[r for r in rows if name=="all" or r["type"]==1]
    return sum(r["arms"][pred]["correct"] for r in xs if pred in r["arms"])/max(1,len([r for r in xs if pred in r["arms"]]))
arms=["full","gold","two_pass","ledger","ledger_det"]
allv=[acc(a,"all") for a in arms]; mhv=[acc(a,"mh") for a in arms]
x=np.arange(len(arms))
plt.figure(figsize=(8,4.5))
plt.bar(x-0.2, allv, 0.4, label="all 20"); plt.bar(x+0.2, mhv, 0.4, label="multi-hop 8")
plt.xticks(x, arms); plt.ylim(0,1.05); plt.ylabel("accuracy")
plt.title("Reasoning diagnostics on dev 20 (gold = oracle, diagnostics only)")
plt.legend(); plt.tight_layout(); plt.savefig("phase9/fig3_reasoning_diag.png", dpi=160); plt.close()
# 4) recall probe (hard-coded from recall_probe output)
ranklers=["hybrid .5/.5 small","dense small","hybrid .5/.5 large","dense large"]
rec30=[0.35,0.65,0.41,0.65]; allcov=[1,4,2,4]; mrr=[0.18,0.29,0.19,0.47]
x=np.arange(4)
plt.figure(figsize=(8,4.5))
plt.bar(x-0.25, rec30, 0.25, label="multi-hop gold rec@30")
plt.bar(x, [c/8 for c in allcov], 0.25, label="all-gold-covered@30 /8")
plt.bar(x+0.25, mrr, 0.25, label="multi-hop MRR")
plt.xticks(x, ranklers, fontsize=8); plt.ylim(0,1.05)
plt.title("Turn-level retrieval probe (dev conv-26, 419 turns)")
plt.legend(); plt.tight_layout(); plt.savefig("phase9/fig4_recall_probe.png", dpi=160); plt.close()
print("figures written")
