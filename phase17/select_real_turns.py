"""Precommit 100 real LoCoMo development turns for extraction audit."""
import json,re,hashlib,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=json.load(open(ROOT/'phase13/data/locomo10.original.json'))
MONTHS=['january','february','march','april','may','june','july','august','september','october','november','december']
def date(c,s):
 m=re.search(r'(\d+):(\d+)\s*(am|pm)\s*on\s*(\d+)\s*(\w+),?\s*(\d+)',c.get(f'session_{s}_date_time',''),re.I)
 if not m:return None
 h,mi,ap,d,mo,y=int(m.group(1)),int(m.group(2)),m.group(3).lower(),int(m.group(4)),m.group(5),int(m.group(6))
 if ap=='pm' and h!=12:h+=12
 if ap=='am' and h==12:h=0
 mm=next((i+1 for i,n in enumerate(MONTHS) if n.startswith(mo.lower())),1)
 return f'{y:04d}-{mm:02d}-{d:02d}'
rng=random.Random(1701); out=[]
for conv in ['conv-26','conv-30','conv-41','conv-42']:
 item=next(x for x in D if x['sample_id']==conv); c=item['conversation']
 turns=[]
 for s in range(1,80):
  for j,m in enumerate(c.get(f'session_{s}') or []):
   t=m.get('text','')
   if len(t)<50: continue
   score=0
   if len(re.split(r'(?<=[.!?])\s+',t))>1: score+=1
   if re.search(r'\b(he|she|they|it|him|her|them)\b',t,re.I): score+=1
   if re.search(r'\b(yesterday|last|ago|next|tomorrow|recently|this)\b',t,re.I): score+=1
   if re.search(r"\b(not|never|cancel|instead|used to|but)\b",t,re.I): score+=1
   turns.append((score,s,j,m.get('speaker',''),t,date(c,s)))
 turns.sort(key=lambda x:(-x[0],x[1],x[2]))
 for score,s,j,spk,t,dt in turns[:25]:
  out.append({'conv':conv,'turn':f'{conv}:{s}:{j}','date':dt,'speaker':spk,'text':t})
p=Path(ROOT/'phase17/data/real_turns.json'); p.write_text(json.dumps(out,indent=1))
meta={'n':len(out),'conversations':['conv-26','conv-30','conv-41','conv-42'],'selection':'top 25 per conversation by heuristic diversity (multi-sentence, pronoun, relative time, correction/negation), deterministic tie-break','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':'frozen before extraction'}
Path(ROOT/'phase17/real_turns_protocol.json').write_text(json.dumps(meta,indent=1)); print(meta)
