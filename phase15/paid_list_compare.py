"""Stage C: matched paid reader comparison on 30 list/count dev questions."""
import json,re,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm import cache
from src.llm.cache import ledger_total
from phase14.run_diagnostics import answer,judge
from phase15.common import load_convs,turns_for,sentences
from phase15.metrics import coverage
HERE=Path(__file__).resolve().parent
def rv(t):
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:40])
 return np.asarray(v,dtype=np.float32)
def is_list(q):
 ql=q.lower()
 return bool(re.match(r'^(what|which|how many)',ql) and (re.search(r'how many',ql) or re.search(r'\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds)\b',ql)))
start=ledger_total()['cost_usd']; rows=[]
for conv in load_convs():
 ts=turns_for(conv); texts=[t['render'] for t in ts]; T=np.stack([rv(x) for x in texts])
 S=[]
 for t in ts:
  for s in sentences(t):
   txt=f"[{t['date']}] {t['speaker']}: {s}"
   S.append({'text':txt,'turn':t['id'],'v':rv(txt)})
 for q in conv['qa']:
  if not is_list(q['question']): continue
  qv=rv(q['question'])
  # v7 top30
  sel=[ts[int(i)] for i in np.argsort(-(T@qv))[:30]]
  ctx7='\n'.join(t['render'] for t in sel)
  # multi-vector full turns to 6500 chars
  sc={}
  for u in S:
   s=float(np.dot(u['v'],qv))
   if u['turn'] not in sc or s>sc[u['turn']]: sc[u['turn']]=s
  m={t['id']:t for t in ts}; sel2=[]; used=0
  for tid in sorted(sc,key=lambda x:-sc[x]):
   t=m[tid]
   if used+len(t['render'])>6500: continue
   sel2.append(t); used+=len(t['render'])
  ctxmv='\n'.join(t['render'] for t in sel2)
  r={'conv':conv['sample_id'],'q':q['question'],'gold':q.get('answer'),'v7_chars':len(ctx7),'mv_chars':len(ctxmv)}
  for name,ctx in [('v7',ctx7),('mv',ctxmv)]:
   a=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],ctx)
   r[name+'_correct']=judge(q['question'],q.get('answer',''),a.get('content') or '')
   r[name+'_answer']=a.get('content')
   c=coverage(q.get('answer',''),ctx); r[name+'_literal']=c['literal']
  rows.append(r); print(len(rows),r['q'][:40],r['v7_correct'],r['mv_correct'],flush=True)
out={'n':len(rows),'v7_correct':sum(r['v7_correct'] for r in rows),'mv_correct':sum(r['mv_correct'] for r in rows),
     'v7_literal':round(float(np.mean([r['v7_literal'] for r in rows])),3),
     'mv_literal':round(float(np.mean([r['mv_literal'] for r in rows])),3),
     'v7_chars':round(float(np.mean([r['v7_chars'] for r in rows])),0),
     'mv_chars':round(float(np.mean([r['mv_chars'] for r in rows])),0),
     'rows':rows,'spend':round(ledger_total()['cost_usd']-start,4)}
json.dump(out,open(HERE/'results'/'paid_list_compare.json','w'),indent=1)
print('v7',out['v7_correct'],'mv',out['mv_correct'],'chars',out['v7_chars'],out['mv_chars'],'spend',out['spend'])
