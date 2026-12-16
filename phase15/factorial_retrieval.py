"""Encoder x depth factorial on dev48 (retrieval metrics; no paid reader)."""
import json,sys,re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'phase12'))
from src.llm import cache
from phase15.common import load_convs,turns_for
from phase15.metrics import coverage,evidence_recall,evidence_precision
from local_embedding import LocalEmbedder,MODELS
HERE=Path(__file__).resolve().parent
Q='Represent this sentence for searching relevant passages: '
def rv(t):
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:30])
 return np.asarray(v,dtype=np.float32)
def gold(q):
 g=set()
 for e in q.get('evidence') or []:
  m=re.match(r'D(\d+):(\d+)',e)
  if m:g.add((int(m.group(1)),int(m.group(2))-1))
 return g
convs=load_convs(); out=[]
# local encoder once
emb=LocalEmbedder(MODELS['bge-base-en-v1.5'],pooling='mean')
for conv in convs:
 ts=turns_for(conv); texts=[t['render'] for t in ts]
 R=np.stack([rv(t) for t in texts]); L=emb.embed(texts,prefix='')
 for arm,enc,pref in [('remote',R,None),('local',L,Q)]:
  Qs=emb.embed([q['question'] for q in conv['qa']],prefix=pref) if arm=='local' else np.stack([rv(q['question']) for q in conv['qa']])
  for k in (20,30):
   for q,qv in zip(conv['qa'],Qs):
    sc=enc@qv; idx=np.argsort(-sc)[:k]; sel=[ts[int(i)] for i in idx]
    ctx='\n'.join(t['render'] for t in sel); c=coverage(q.get('answer',''),ctx)
    out.append({'arm':arm,'k':k,'literal':c['literal'],'semantic':c['semantic'],
      'ev_recall':evidence_recall([t['id'] for t in sel],gold(q)),
      'ev_precision':evidence_precision([t['id'] for t in sel],gold(q)),
      'chars':len(ctx)})
json.dump(out,open(HERE/'results'/'factorial_rows.json','w'),indent=1)
agg={}
for arm in ('remote','local'):
 for k in (20,30):
  s=[x for x in out if x['arm']==arm and x['k']==k]
  agg[f'{arm}_{k}']={m:round(float(np.mean([x[m] for x in s])),3) for m in ('literal','semantic','ev_recall','ev_precision','chars')}
  print(f'{arm}_{k}',agg[f'{arm}_{k}'])
json.dump(agg,open(HERE/'results'/'factorial.json','w'),indent=1)
