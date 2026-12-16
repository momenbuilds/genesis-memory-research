"""Batch source-grounded fact extraction over four LoCoMo dev conversations."""
import json,sys,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm.explabs import chat
from src.llm.cache import ledger_total
from phase15.common import load_convs,turns_for
HERE=Path(__file__).resolve().parent
PROMPT='''Extract explicit source-grounded facts from each turn. Return ONLY a JSON array.
Each item: {"source_turn":string,"subject":string,"predicate":string,"object":string,"speaker":string,"time":string|null,"negated":boolean,"modality":"asserted|cancelled|hypothetical|planned","source_quote":string,"confidence":0.0-1.0}.
Rules: source_turn must be the given id; speaker must be the turn speaker; do not invent; object must appear in the quote; mark plans/cancelled/hypothetical; no commentary.
Turns:
{turns}'''
def batches(n=8):
 allt=[]
 for conv in load_convs():
  for t in turns_for(conv): allt.append(t)
 for i in range(0,len(allt),n): yield allt[i:i+n]
def run(batch):
 txt="\n".join(f"ID={t['id']} | date={t['date']} | speaker={t['speaker']} | text={t['text']}" for t in batch)
 p=PROMPT.replace('{turns}',txt)
 r=chat('claude-haiku-5.5',[{'role':'user','content':p}],max_tokens=2500)
 return {'turns':[t['id'] for t in batch],'content':r.get('content') or '','prompt_tokens':r.get('prompt_tokens'),'completion_tokens':r.get('completion_tokens'),'cost':r.get('cost_usd')}
start=ledger_total()['cost_usd']; bs=list(batches()); out=[]
with ThreadPoolExecutor(max_workers=4) as ex:
 for i,r in enumerate(ex.map(run,bs)):
  out.append(r)
  if (i+1)%25==0: print(i+1,len(bs),flush=True)
json.dump(out,open(HERE/'results'/'batch_extraction.json','w'),indent=1)
facts=[]; bad=0
for r in out:
 try: arr=json.loads(r['content'][r['content'].find('['):r['content'].rfind(']')+1])
 except Exception: bad+=1; continue
 uid={t['turn']:t for t in []}
 for x in arr:
  if isinstance(x,dict) and x.get('source_turn') and x.get('object'): facts.append(x)
json.dump(facts,open(HERE/'data'/'batch_facts.json','w'),indent=1)
print('batches',len(bs),'empty/bad',bad,'facts',len(facts),'spend',round(ledger_total()['cost_usd']-start,4))
