"""Source-grounded fact extraction pilot on the world-state benchmark."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm.explabs import chat
from src.llm.cache import ledger_total
from phase16.world_benchmark import build_world
HERE=Path(__file__).resolve().parent
D=json.load(open(HERE/'data'/'world_dev.json'))[1]  # B: multi-sentence turns
facts={f.id:f for f in build_world(1601)}
PROMPT='''Extract every explicit fact from the source text. Return ONLY a JSON array.
Each item: {"subject":string,"predicate":string,"object":string,"speaker":string,"time":string|null,"negated":boolean,"modality":"asserted|cancelled|hypothetical","source_quote":string}.
Rules: use the speaker label from the source; do not invent values; keep numbers and names exact; if no time is stated use null; mark cancelled/hypothetical plans. Do not add commentary.
Speaker (use this value for every speaker field): {speaker}
Source:
{speech}'''
start=ledger_total()['cost_usd']; rows=[]
for t in D['turns'][:25]:
    r=chat('claude-haiku-5.5',[{'role':'user','content':PROMPT.replace('{speech}',t['text']).replace('{speaker}',t['speaker'])}],max_tokens=1200)
    txt=r.get('content') or ''
    try:
        arr=json.loads(txt[txt.find('['):txt.rfind(']')+1])
    except Exception:
        arr=[]
    gold=[facts[i] for i in t['fact_ids']]
    gv={f.value.lower() for f in gold}
    ex=[str(x.get('object','')).lower() for x in arr if isinstance(x,dict)]
    hit=sum(1 for v in gv if any(v in e or e in v for e in ex))
    halluc=sum(1 for e in ex if e and e not in t['text'].lower() and not any(e in g.lower() for g in gv))
    sp=[str(x.get('speaker','')) for x in arr if isinstance(x,dict)]
    tm=[x.get('time') for x in arr if isinstance(x,dict)]
    rows.append({'turn':t['id'],'speaker':t['speaker'],'gold_n':len(gold),'extracted_n':len(arr),
                 'gold_values':sorted(gv),'extracted':ex,'recall':hit/max(1,len(gv)),
                 'speakers':sp,'times':tm,'hallucinated_values':halluc,'raw':txt[:200]})
    print(t['id'],len(arr),'gold',len(gv),'hit',hit,'halluc',halluc,flush=True)
out={'n':len(rows),'recall':round(sum(r['recall'] for r in rows)/len(rows),3),
     'speaker_accuracy':round(sum(1 for r in rows if all(s==r['speaker'] for s in r['speakers']))/len(rows),3),
     'hallucinated_values':sum(r['hallucinated_values'] for r in rows),
     'spend':round(ledger_total()['cost_usd']-start,4),'rows':rows}
json.dump(out,open(HERE/'results'/'fact_extraction.json','w'),indent=1)
print('recall',out['recall'],'spend',out['spend'])
