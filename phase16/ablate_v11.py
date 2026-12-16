"""Equal-character ablation of the Phase-15 v11 development gain."""
import json,re,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm import cache
from src.llm.cache import ledger_total
from phase14.run_diagnostics import answer,judge
from phase15.common import load_convs,turns_for,sentences
HERE=Path(__file__).resolve().parent
def rv(t):
 v=cache.get('embed:text-embedding-3-small',t)
 if v is None: raise RuntimeError(t[:30])
 return np.asarray(v,dtype=np.float32)
def is_list(q):
 ql=q.lower(); return bool(re.match(r'^(what|which|how many)',ql) and (re.search(r'how many',ql) or re.search(r'\b(items|places|activities|events|causes|hobbies|games|foods|desserts|states|countries|locations|sports|classes|groups|things|kinds)\b',ql)))
start=ledger_total()['cost_usd']; rows=[]
for conv in load_convs():
 ts=turns_for(conv); T=np.stack([rv(t['render']) for t in ts]); S=[]
 for t in ts:
  for s in sentences(t):
   txt=f"[{t['date']}] {t['speaker']}: {s}"; S.append({'turn':t['id'],'v':rv(txt)})
 for q in conv['qa']:
  if not is_list(q['question']): continue
  qv=rv(q['question']); order=np.argsort(-(T@qv)); sel=[ts[int(i)] for i in order[:30]]
  ctx7='\n'.join(t['render'] for t in sel); b7=len(ctx7)
  sc={}
  for u in S:
   s=float(np.dot(u['v'],qv))
   if u['turn'] not in sc or s>sc[u['turn']]: sc[u['turn']]=s
  m={t['id']:t for t in ts}; ranked=[m[tid] for tid in sorted(sc,key=lambda x:-sc[x])]
  # v11 equal: same char budget as v7
  eq=[]; used=0
  for t in ranked:
   if used+len(t['render'])>b7: continue
   eq.append(t); used+=len(t['render'])
  # v7 expanded: turn ranking to the v11 6500 budget
  ex=[]; used=0
  for i in order:
   t=ts[int(i)]
   if used+len(t['render'])>6500: continue
   ex.append(t); used+=len(t['render'])
  ctx_eq='\n'.join(t['render'] for t in eq); ctx_ex='\n'.join(t['render'] for t in ex)
  r={'q':q['question'],'gold':q.get('answer'),'chars_v7':b7,'chars_eq':len(ctx_eq),'chars_ex':len(ctx_ex)}
  for name,ctx in [('v7',ctx7),('mv', '\n'.join(t['render'] for t in ranked[:30])),('mv_eq',ctx_eq),('v7_ex',ctx_ex)]:
   a=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],ctx)
   r[name]=judge(q['question'],q.get('answer',''),a.get('content') or '')
   r[name+'_ans']=a.get('content'); r[name+'_tokens']=a.get('prompt_tokens')
  rows.append(r); print(len(rows),r['v7'],r['mv'],r['mv_eq'],r['v7_ex'],flush=True)
out={'n':len(rows),'v7':sum(x['v7'] for x in rows),'mv':sum(x['mv'] for x in rows),'mv_eq':sum(x['mv_eq'] for x in rows),'v7_ex':sum(x['v7_ex'] for x in rows),
     'chars_v7':round(np.mean([x['chars_v7'] for x in rows]),0),'chars_eq':round(np.mean([x['chars_eq'] for x in rows]),0),'chars_ex':round(np.mean([x['chars_ex'] for x in rows]),0),
     'v7_tokens':round(np.mean([x.get('v7_tokens',0) for x in rows]),0),'mv_eq_tokens':round(np.mean([x.get('mv_eq_tokens',0) for x in rows]),0),
     'spend':round(ledger_total()['cost_usd']-start,4),'rows':rows}
json.dump(out,open(HERE/'results'/'ablation.json','w'),indent=1)
print({k:out[k] for k in ('v7','mv','mv_eq','v7_ex','chars_v7','chars_eq','chars_ex','spend')})
