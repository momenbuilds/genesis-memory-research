"""Controlled extraction-omission and targeted source-recovery test (world eval)."""
import json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from phase16.world_benchmark import build_world,render
HERE=Path(__file__).resolve().parent
D=json.load(open(ROOT/'phase16/data/world_eval.json'))
ALIAS={'A':'Ari','B':'Bea','Cy':'Cyrus','Dee':'Dana','E':'Eli'}
rng=random.Random(1702); rows=[]
for m in D:
 facts=build_world(1605); render(facts,m['mode'],random.Random(1))
 keep=[f for f in facts if f.predicate not in ('likes_food','job') and rng.random()<0.6]  # simulate extraction recall 0.6
 turns={t['id']:t for t in m['turns']}
 for q in m['questions']:
  kind=q['kind']; ent=next((p for p in ['Ari','Bea','Cyrus','Dana','Eli'] if p in q['question']),None)
  if not ent:
   for a,p in ALIAS.items():
    if a in q['question'].split(): ent=p; break
  pred={'possessions':'possesses','visits':'visited','hobbies':'hobby','pets':'pet','current_preference':'likes_food','count':'visited','temporal':'visited','alias':'possesses'}[kind]
  gold=set(str(q['answer']).lower().replace('yes','').split(', '))
  gold={g.strip() for g in gold if g.strip()}
  def vals(fs, mode):
   out=set()
   for f in fs:
    if f.entity!=ent or f.predicate!=pred: continue
    if mode=='current' and f.valid_to is not None and f.valid_to<'2023-03-01': continue
    out.add(f.value.lower())
   return out
  base=vals(keep,'current' if kind=='current_preference' else 'all')
  # recovery: all raw turns by speaker whose text matches predicate cue
  cue={'possesses':'collect','visited':'visit','hobby':'hobby','pet':'pet','likes_food':'like'}.get(pred,'')
  rec=set()
  for t in m['turns']:
   if t['speaker']==ent and cue in t['text'].lower():
    rec |= vals([f for f in facts if f.source_turn==t['id']],'current' if kind=='current_preference' else 'all')
  rows.append({'mode':m['mode'],'kind':kind,'base':len(base&gold)/max(1,len(gold)),'recover':len((base|rec)&gold)/max(1,len(gold)),
               'base_vals':len(base),'rec_vals':len(rec)})
out={}
for k in ('base','recover'):
 out[k]=round(sum(r[k] for r in rows)/len(rows),3)
out['n']=len(rows); out['by_mode']={}
for mode in sorted({r['mode'] for r in rows}):
 sub=[r for r in rows if r['mode']==mode]
 out['by_mode'][mode]={'base':round(sum(r['base'] for r in sub)/len(sub),3),'recover':round(sum(r['recover'] for r in sub)/len(sub),3)}
json.dump(out,open(HERE/'results'/'recovery_eval.json','w'),indent=1); print(out)
