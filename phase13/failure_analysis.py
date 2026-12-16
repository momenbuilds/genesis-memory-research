"""Diagnose frozen-protocol errors without paid calls.

Reads existing run reports only.  Writes a compact summary plus a per-question
error table to phase13/analysis/.  Does not select questions or edit prompts.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT.parent / "memorybench" / "data" / "runs"
OUT = Path(__file__).resolve().parent / "analysis"
CONVS = ["conv-43", "conv-44", "conv-47", "conv-48", "conv-49", "conv-50"]
OUT.mkdir(exist_ok=True)


def run_id(conv, arm):
    if arm == "genesis_c" and conv == "conv-50":
        return f"mb-p13-{conv}-genesis_c2"
    return f"mb-p13-{conv}-{arm}"


rows = []
for conv in CONVS:
    for arm in ("genesis7", "genesis_c", "rag"):
        p = RUNS / run_id(conv, arm) / "report.json"
        if not p.exists():
            continue
        r = json.load(open(p))
        for e in r["evaluations"]:
            rm = e.get("retrievalMetrics") or {}
            rows.append({
                "conv": conv, "arm": arm, "qid": e["questionId"],
                "type": e["questionType"], "score": int(e["score"]),
                "question": e["question"], "gold": e["groundTruth"],
                "pred": e["hypothesis"], "label": e["label"],
                "hit": rm.get("hitAtK"), "precision": rm.get("precisionAtK"),
                "recall": rm.get("recallAtK"), "mrr": rm.get("mrr"),
                "search_ms": e.get("searchDurationMs"),
                "answer_ms": e.get("answerDurationMs"),
            })

json.dump(rows, open(OUT / "question_rows.json", "w"), indent=1)

for arm in ("genesis7", "genesis_c", "rag"):
    a = [x for x in rows if x["arm"] == arm]
    if not a:
        continue
    by = defaultdict(lambda: [0, 0])
    for x in a:
        by[x["type"]][1] += 1
        by[x["type"]][0] += x["score"]
    print(f"\n{arm}: {sum(x['score'] for x in a)}/{len(a)}")
    for t, (c, n) in sorted(by.items()):
        print(f"  {t:12s} {c:2d}/{n:2d} = {c/n:.0%}")
    wrong = [x for x in a if not x["score"]]
    rh = [x["hit"] for x in a if x["score"] and x["hit"] is not None]
    wh = [x["hit"] for x in wrong if x["hit"] is not None]
    if rh and wh:
        print(f"  hit@k correct {sum(rh)/len(rh):.2f} | wrong {sum(wh)/len(wh):.2f}")
    print(f"  wrong questions: {len(wrong)}")

# Same-question disagreements expose reader vs retrieval, not tuning.
piv = defaultdict(dict)
for x in rows:
    piv[(x["conv"], x["qid"])][x["arm"]] = x
dis = Counter()
for k, v in piv.items():
    if "genesis7" in v and "rag" in v:
        dis[("v7", v["genesis7"]["score"], "rag", v["rag"]["score"])] += 1
print("\ngenesis7 vs rag joint outcomes:", dict(dis))
