import json,re,sys
sys.path.insert(0,'.')
from phase15.common import load_convs,turns_for,sentences
from phase15.metrics import coverage
from src.llm import cache
import numpy as np
rows=[]
for conv in load_convs():
 ts=turns_for(conv)
 for t in ts: t['v']=np.asarray(cache.get('embed:text-embedding-3-small',t['render']),dtype=np.float32)
 S=[]
 for t in ts:
  for s in sentences(t):
   txt=f"[{t['date']}] {t['speaker']}: {s}"
   S.append({'text':txt,'turn':t['id'],'v':np.asarray(cache.get('embed:text-embedding-3-small',txt),dtype=np.float32)})
 for q in conv['qa']:
  if not re.match(r'^(what|which|how many)',q['question'].lower()): continue
  if not (re.search(r'how many',q['question'],re.I) or re.search(r'\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds)\b',q['question'],re.I)): continue
  qv=np.asarray(cache.get('embed:text-embedding-3-small',q['question']),dtype=np.float32)
  sc=np.stack([u['v'] for u in S])@qv; order=np.argsort(-sc)
  by={}
  for i in order:
   u=S[int(i)]; by.setdefault(u['turn'],0)
   if by[u['turn']]==0: by[u['turn']]=float(sc[int(i)])
  m={t['id']:t for t in ts}; sel=[]; used=0
  for tid in sorted(by,key=lambda x:-by[x]):
   t=m[tid]
   if used+len(t['render'])>6500: continue
   sel.append(t); used+=len(t['render'])
  ctx='\n'.join(t['render'] for t in sel); c=coverage(q.get('answer',''),ctx)
  rows.append({'conv':conv['sample_id'],'q':q['question'],'gold':q.get('answer'),'literal':c['literal'],'semantic':c['semantic'],'ctx':ctx})
  if len(rows)>=20: break
 if len(rows)>=20: break
json.dump(rows,open('phase15/results/metric_audit_contexts.json','w'),indent=1)
for n,r in enumerate(rows,1):
 print(f"{n}. L={r['literal']:.2f} S={r['semantic']:.2f} {r['q'][:60]} | G={str(r['gold'])[:45]}")
 print('   ',r['ctx'][:220].replace('\n',' | '))
