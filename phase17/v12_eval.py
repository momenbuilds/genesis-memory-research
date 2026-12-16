"""v12 pilot: rule facts + raw fallback, matched reader on 30 list questions."""
import json,re,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm import cache
from src.llm.cache import ledger_total
from phase14.run_diagnostics import answer,judge
from phase15.common import load_convs,turns_for
from phase17.rule_extract import extract
HERE=Path(__file__).resolve().parent
def rv(t):
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:30])
 return np.asarray(v,dtype=np.float32)
def is_list(q):
 ql=q.lower(); return bool(re.match(r'^(what|which|how many)',ql) and (re.search(r'how many',ql) or re.search(r'\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds)\b',ql)))
start=ledger_total()['cost_usd']; rows=[]
for conv in load_convs():
 ts=turns_for(conv); T=np.stack([rv(t['render']) for t in ts]); facts=[]
 for t in ts: facts+=extract(t)
 by={}
 for f in facts: by.setdefault((f.entity,f.predicate),[]).append(f)
 for q in conv['qa']:
  if not is_list(q['question']): continue
  ql=q['question'].lower(); ent=next((p for p in [conv['conversation'].get('speaker_a'),conv['conversation'].get('speaker_b')] if p and p.lower() in ql),None)
  pred=None
  if 'collect' in ql or 'items' in ql: pred='possesses'
  elif 'hobb' in ql: pred='hobby'
  elif 'pet' in ql: pred='pet'
  elif 'food' in ql: pred='likes_food'
  elif 'visit' in ql or 'places' in ql or 'been to' in ql: pred='visited'
  qv=rv(q['question']); raw=[ts[int(i)] for i in np.argsort(-(T@qv))[:30]]
  sel=list(raw)
  matched=by.get((ent,pred),[]) if ent and pred else []
  if matched:
   ft={f.source for f in matched}; extra=[t for t in ts if t['id'] in ft]
   # dual: facts first, then raw fallback under 6500 chars
   ctxparts=[]; used=0
   for t in extra+raw:
    if t['id'] in {x['id'] for x in ctxparts}: continue
    if used+len(t['render'])>6500: continue
    ctxparts.append(t); used+=len(t['render'])
   sel=ctxparts
  ctx='\n'.join(t['render'] for t in sel)
  a=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],ctx)
  ok=judge(q['question'],q.get('answer',''),a.get('content') or '')
  # v7 baseline from same retrieval (different context only if matched)
  ctx7='\n'.join(t['render'] for t in raw)
  a7=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],ctx7)
  ok7=judge(q['question'],q.get('answer',''),a7.get('content') or '')
  rows.append({'q':q['question'],'facts':len(matched),'v7':ok7,'v12':ok,'chars':len(ctx),'chars7':len(ctx7)})
  print(len(rows),len(matched),ok7,ok,flush=True)
out={'n':len(rows),'v7':sum(r['v7'] for r in rows),'v12':sum(r['v12'] for r in rows),'spend':round(ledger_total()['cost_usd']-start,4),'rows':rows}
json.dump(out,open(HERE/'results'/'v12_pilot.json','w'),indent=1)
print('v7',out['v7'],'v12',out['v12'],'spend',out['spend'])
