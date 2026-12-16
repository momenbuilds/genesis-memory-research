"""Retrieval-only latency and index-size comparison on dev conversations."""
import json,time,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm import cache
from phase15.common import load_convs,turns_for,sentences
HERE=Path(__file__).resolve().parent
def rv(t):
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:30])
 return np.asarray(v,dtype=np.float32)
rows=[]; n_turn=n_view=0
for conv in load_convs():
 ts=turns_for(conv); T=np.stack([rv(t['render']) for t in ts]); n_turn+=len(ts)
 S=[]
 for t in ts:
  for s in sentences(t):
   txt=f"[{t['date']}] {t['speaker']}: {s}"; S.append((t['id'],rv(txt)))
 n_view+=len(S); M=np.stack([v for _,v in S]); ids=np.array([i for i,_ in S])
 for q in conv['qa']:
  qv=rv(q['question'])
  t0=time.perf_counter(); _=T@qv; _=np.argsort(-_)[:30]; t1=time.perf_counter()
  s=M@qv; best={}
  for i,x in enumerate(ids):
   if x not in best or s[i]>best[x]: best[x]=s[i]
  t2=time.perf_counter()
  rows.append({'v7_ms':(t1-t0)*1000,'mv_ms':(t2-t0)*1000})
out={'n':len(rows),'v7_ms_mean':round(float(np.mean([r['v7_ms'] for r in rows])),3),'mv_ms_mean':round(float(np.mean([r['mv_ms'] for r in rows])),3),
     'v7_ms_p95':round(float(np.percentile([r['v7_ms'] for r in rows],95)),3),'mv_ms_p95':round(float(np.percentile([r['mv_ms'] for r in rows],95)),3),
     'turn_units':n_turn,'sentence_views':n_view,'index_multiplier':round(n_view/n_turn,2)}
json.dump(out,open(HERE/'results'/'latency.json','w'),indent=1); print(out)
