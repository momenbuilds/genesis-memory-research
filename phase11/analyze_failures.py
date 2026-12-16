"""Offline inspection of the two reserved multi-hop misses (conv-30 q4/q11).

These are development examples only: no prompt, retrieval or label changes are
derived from them.  Reads the archived report summaries; no network.
"""
import json, re
from pathlib import Path

OUT = Path(__file__).resolve().parent
RUNS = OUT.parent / "phase10" / "memorybench" / "runs"
IDS = ("mb-res-genesis7", "mb-p10-sm-res")
QIDS = ("conv-30-q4", "conv-30-q11")
KEYWORDS = ("dance competition", "networking", "fair", "lost my job",
            "january", "february", "june", "grand opening", "opening")


def items(e):
    out = []
    for x in e.get("searchResults") or []:
        if isinstance(x, dict):
            out.append(x.get("content") or x.get("memory") or x.get("chunk") or "")
        else:
            out.append(str(x))
    return out


def main():
    data = {}
    for run in IDS:
        r = json.load(open(RUNS / run / "report_summary.json"))
        data[run] = {e["questionId"]: e for e in r["evaluations"]}
    rows = {}
    for qid in QIDS:
        rows[qid] = {}
        for run in IDS:
            e = data[run][qid]
            texts = items(e)
            rows[qid][run] = {
                "question": e["question"],
                "gold": e["groundTruth"],
                "hypothesis": e.get("hypothesis"),
                "correct": bool(int(e.get("score") or 0)),
                "keyword_items": {k: [i for i, t in enumerate(texts) if k in t.lower()]
                                  for k in KEYWORDS},
            }
    json.dump(rows, open(OUT / "failure_analysis.json", "w"), indent=1)
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
