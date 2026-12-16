"""Execute the actual FactIndex API on the frozen world benchmark."""
import json,re,sys,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from phase16.world_benchmark import build_world, render
from phase16.fact_index import FactIndex, FactRecord
HERE=Path(__file__).resolve().parent
D=json.load(open(ROOT/'phase16/data/world_eval.json'))
ALIAS={'A':'Ari','B':'Bea','Cy':'Cyrus','Dee':'Dana','E':'Eli'}
rows=[]
for m in D:
    facts=build_world(1605); render(facts,m['mode'],random.Random(1))
    recs=[FactRecord(f.entity,f.predicate,f.value,f.event_time,f.valid_from,f.valid_to,f.speaker,f.negated,f.modality,f.source_turn) for f in facts]
    idx=FactIndex(recs,aliases=ALIAS)
    turns={t['id']:t for t in m['turns']}
    for q in m['questions']:
        ent=next((p for p in ['Ari','Bea','Cyrus','Dana','Eli'] if p in q['question']),None)
        if not ent:
            for a,p in ALIAS.items():
                if a in q['question'].split(): ent=p; break
        kind=q['kind']
        pred={'possessions':'possesses','visits':'visited','hobbies':'hobby','pets':'pet','current_preference':'likes_food','count':'visited','temporal':'visited','alias':'possesses'}[kind]
        on='2023-03-01' if kind=='current_preference' else None
        if kind=='temporal':
            ev=idx.query_events(ent,pred,'2023-03-01','2023-04-30'); vals=list(dict.fromkeys(f.value for f in ev)); src=sorted({f.source_turn for f in ev})
        else:
            vals=idx.values(ent,pred,on_date=on); src=idx.sources(ent,pred,on_date=on)
        if kind=='count': got=str(len(vals))
        elif kind=='alias':
            target=q['question'].split()[2] if len(q['question'].split())>2 else ''
            got='yes' if any(v.lower() in q['question'].lower() for v in idx.values(ent,pred)) else 'no'
        else: got=', '.join(vals)
        canon=lambda x: ', '.join(sorted(v.strip() for v in str(x).split(',') if v.strip()))
        prov_ok=all(any(v.lower() in turns[s]['text'].lower() for s in src) for v in vals) if vals else False
        rows.append({'mode':m['mode'],'q':q['question'],'kind':kind,'gold':q['answer'],'got':got,
                     'exact':canon(got)==canon(q['answer']),'provenance':src,'provenance_ok':prov_ok})
uniq={}
for r in rows: uniq.setdefault(r['q'],[]).append(r)
out={'repeated_n':len(rows),'repeated_exact':sum(r['exact'] for r in rows),
     'unique_n':len(uniq),'unique_exact':sum(1 for q,rs in uniq.items() if all(r['exact'] for r in rs)),
     'provenance_ok':sum(r['provenance_ok'] for r in rows),
     'provenance_missing':sum(1 for r in rows if not r['provenance']),
     'rows':rows}
json.dump(out,open(HERE/'results'/'factindex_eval.json','w'),indent=1)
print({k:out[k] for k in ('repeated_n','repeated_exact','unique_n','unique_exact','provenance_ok','provenance_missing')})
for r in rows[:3]: print(r['q'],'|',r['gold'],'|',r['got'],r['exact'],r['provenance_ok'])
