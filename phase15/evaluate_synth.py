"""Frozen synthetic held-out test: v7 vs list-routed multi-vector."""
import json,re,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm.explabs import embed
from src.llm.cache import ledger_total
from phase14.run_diagnostics import answer,judge
from phase15.common import turns_for,sentences
from phase15.metrics import coverage
HERE=Path(__file__).resolve().parent
D=json.load(open(HERE/'data'/'synth_independent.json'))
def rv(t):
 from src.llm import cache
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:30])
 return np.asarray(v,dtype=np.float32)
def is_list(q):
 ql=q.lower(); return bool(re.match(r'^(what|which|how many)',ql) and (re.search(r'how many',ql) or re.search(r'\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds|pets)\b',ql)))
start=ledger_total()['cost_usd']; rows=[]
for conv in D:
 ts=turns_for(conv); texts=[t['render'] for t in ts]
 embed(texts); embed([q['question'] for q in conv['qa']])
 T=np.stack([rv(t) for t in texts])
 S=[]
 stexts=[]
 for t in ts:
  for s in sentences(t):
   stexts.append(f"[{t['date']}] {t['speaker']}: {s}")
 embed(stexts); tv={x:rv(x) for x in set(stexts)}
 for t in ts:
  for s in sentences(t):
   txt=f"[{t['date']}] {t['speaker']}: {s}"; S.append({'text':txt,'turn':t['id'],'v':tv.get(txt)})
 for q in conv['qa']:
  qv=rv(q['question']); sel=[ts[int(i)] for i in np.argsort(-(T@qv))[:30]]
  ctx7='\n'.join(t['render'] for t in sel); ctx=ctx7; route='v7'
  if is_list(q['question']):
   sc={}
   for u in S:
    s=float(np.dot(u['v'],qv))
    if u['turn'] not in sc or s>sc[u['turn']]: sc[u['turn']]=s
   m={t['id']:t for t in ts}; sel2=[]; used=0
   for tid in sorted(sc,key=lambda x:-sc[x]):
    t=m[tid]
    if used+len(t['render'])>6500: continue
    sel2.append(t); used+=len(t['render'])
   ctx='\n'.join(t['render'] for t in sel2); route='mv'
  r={'q':q['question'],'route':route,'v7_chars':len(ctx7),'ctx_chars':len(ctx)}
  for name,c in [('v7',ctx7),('sys',ctx)]:
   a=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],c)
   r[name+'_correct']=judge(q['question'],q.get('answer',''),a.get('content') or '')
   r[name+'_answer']=a.get('content'); r[name+'_literal']=coverage(q.get('answer',''),c)['literal']
  rows.append(r); print(len(rows),route,r['v7_correct'],r['sys_correct'],flush=True)
w=sum(1 for x in rows if x['v7_correct'] and not x['sys_correct']); l=sum(1 for x in rows if not x['v7_correct'] and x['sys_correct'])
out={'n':len(rows),'v7':sum(x['v7_correct'] for x in rows),'sys':sum(x['sys_correct'] for x in rows),'v7only':w,'sysonly':l,'ties':len(rows)-w-l,
 'v7_literal':round(float(np.mean([x['v7_literal'] for x in rows])),3),'sys_literal':round(float(np.mean([x['sys_literal'] for x in rows])),3),
 'v7_chars':round(float(np.mean([x['v7_chars'] for x in rows])),0),'sys_chars':round(float(np.mean([x['ctx_chars'] for x in rows])),0),
 'spend':round(ledger_total()['cost_usd']-start,4),'rows':rows}
json.dump(out,open(HERE/'results'/'synth_eval.json','w'),indent=1)
print('v7',out['v7'],'sys',out['sys'],'W/L',w,l,'chars',out['v7_chars'],out['sys_chars'],'spend',out['spend'])
