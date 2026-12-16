"""Stage B: fill remote embedding cache for dev representations (small cost)."""
import json, sys, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm.explabs import embed
from src.llm.cache import ledger_total
from phase15.common import load_convs, turns_for, sentences, clauses
convs=load_convs()
texts={"turn":set(),"sentence":set(),"clause":set()}
for c in convs:
    for t in turns_for(c):
        texts["turn"].add(t["render"])
        for s in sentences(t): texts["sentence"].add(f"[{t['date']}] {t['speaker']}: {s}")
        for s in clauses(t): texts["clause"].add(f"[{t['date']}] {t['speaker']}: {s}")
start=ledger_total()["cost_usd"]
for kind,ts in texts.items():
    ts=sorted(ts)
    for i in range(0,len(ts),256):
        embed(ts[i:i+256])
    print(kind,len(ts),"ledger",round(ledger_total()["cost_usd"],4),flush=True)
print("spend",round(ledger_total()["cost_usd"]-start,4))
