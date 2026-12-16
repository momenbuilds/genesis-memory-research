"""Paid diagnostic: local BGE-base, top-30, same reader/judge/prompt/format."""
import json,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'phase12'))
from phase14.run_diagnostics import answer,judge
from local_embedding import LocalEmbedder,MODELS
from src.llm.cache import ledger_total
HERE=Path(__file__).resolve().parent
D=json.load(open(ROOT/'phase13/data/conv-41_dev60.json'))[0]; c=D['conversation']
def date(s):
 import re
 m=re.search(r'(\d+):(\d+)\s*(am|pm)\s*on\s*(\d+)\s*(\w+),?\s*(\d+)',c.get(f'session_{s}_date_time',''),re.I)
 if not m:return 'unknown'
 h,mi,ap,d,mo,y=int(m.group(1)),int(m.group(2)),m.group(3).lower(),int(m.group(4)),m.group(5),int(m.group(6))
 if ap=='pm' and h!=12:h+=12
 if ap=='am' and h==12:h=0
 ms=['january','february','march','april','may','june','july','august','september','october','november','december']
 mm=next((i+1 for i,n in enumerate(ms) if n.startswith(mo.lower())),1)
 return f'{y:04d}-{mm:02d}-{d:02d}'
turns=[]
for s in range(1,80):
 for j,m in enumerate(c.get(f'session_{s}') or []):
  turns.append(f"[{date(s)}] {m.get('speaker')}: {m.get('text','')}")
emb=LocalEmbedder(MODELS['bge-base-en-v1.5'],pooling='mean')
T=emb.embed(turns,prefix='')
Q=emb.embed([q['question'] for q in D['qa']],prefix='Represent this sentence for searching relevant passages: ')
start=ledger_total()['cost_usd']; rows=[]
for q,qv in zip(D['qa'],Q):
 idx=np.argsort(-(T@qv))[:30]; ctx='\n'.join(turns[int(i)] for i in idx)
 a=answer('deepseek-v4.1-flash-1214-uncensored',q['question'],ctx)
 ok=judge(q['question'],q.get('answer',''),a.get('content') or '')
 rows.append({'q':q['question'],'correct':ok,'answer':a.get('content'),'chars':len(ctx)})
out={'encoder':'bge-base-en-v1.5','k':30,'correct':sum(r['correct'] for r in rows),'n':len(rows),'rows':rows,'spend':round(ledger_total()['cost_usd']-start,4)}
json.dump(out,open(HERE/'results'/'local_top30_reader.json','w'),indent=1)
print(out['correct'],'/',out['n'],'spend',out['spend'])
