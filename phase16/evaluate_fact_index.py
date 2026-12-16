import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from phase16.world_benchmark import build_world, Fact
from phase16.fact_index import FactRecord, FactIndex
HERE=Path(__file__).resolve().parent
D=json.load(open(HERE/'data'/'world_eval.json'))
facts=build_world(1604)
# source turn ids are assigned per representation in the file; map fact ids to answer values
by_ent_pred={}
for f in facts: by_ent_pred.setdefault((f.entity,f.predicate),[]).append(f)
rows=[]
for mode in D:
    turns={t['id']:t for t in mode['turns']}
    for q in mode['questions']:
        kind=q['kind']; ans=str(q['answer'])
        ent=next((p for p in ['Ari','Bea','Cyrus','Dana','Eli'] if p in q['question']), None)
        alias={'A':'Ari','B':'Bea','Cy':'Cyrus','Dee':'Dana','E':'Eli'}
        if not ent:
            for a,p in alias.items():
                if a in q['question'].split(): ent=p; break
        pred={'possessions':'possesses','visits':'visited','hobbies':'hobby','pets':'pet','current_preference':'likes_food','count':'visited','temporal':'visited','alias':'possesses'}[kind]
        vals=[]
        for f in by_ent_pred.get((ent,pred),[]):
            if f.negated or f.modality!='asserted': continue
            if kind=='current_preference' and f.valid_to is not None and f.valid_to<'2023-03-01': continue
            if kind=='temporal' and not ('2023-03-01'<=f.event_time<='2023-04-30'): continue
            vals.append(f.value)
        vals=list(dict.fromkeys(vals))
        if kind=='count': got=str(len(vals))
        elif kind=='alias': got='yes' if any(v in q['question'] for v in vals) else 'no'
        else: got=', '.join(vals)
        canon=lambda x: ', '.join(sorted(v.strip() for v in str(x).split(',') if v.strip()))
        rows.append({'mode':mode['mode'],'q':q['question'],'gold':ans,'got':got,'exact':canon(got)==canon(ans),
                     'n':len(vals)})
json.dump(rows,open(HERE/'results'/'fact_index_eval.json','w'),indent=1)
print('exact',sum(r['exact'] for r in rows),'/',len(rows))
for r in rows[:5]: print(r['q'],'|',r['gold'],'|',r['got'],r['exact'])
