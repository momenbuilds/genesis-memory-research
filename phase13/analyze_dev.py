"""Analyze development runs (conv-41) without touching the frozen partition."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT.parent / "memorybench" / "data" / "runs"
OUT = Path(__file__).resolve().parent / "analysis"

tags = sys.argv[1:] or ["dev1"]
for tag in tags:
    runs = sorted(RUNS.glob(f"mb-dev-*{tag}*")) if not tag.startswith("mb-") else [RUNS / tag]
    for run in runs:
        p = run / "report.json"
        if not p.exists():
            print(tag, "missing", run.name)
            continue
        r = json.load(open(p))
        s = r["summary"]
        print(f"{run.name}: {s['correctCount']}/{s['totalQuestions']} = {s['accuracy']:.1%} "
              f"ctx={r['tokens']['avgContextTokens']} search={r['memscoreComponents']['latencyMs']}ms")
        for k, v in r["byQuestionType"].items():
            print(f"  {k:12s} {v['correct']:2d}/{v['total']:2d}")
