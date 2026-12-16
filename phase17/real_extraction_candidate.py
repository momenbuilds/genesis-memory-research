import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.llm.explabs import chat
from src.llm.cache import ledger_total
HERE=Path(__file__).resolve().parent
T=json.load(open(HERE/'data'/'real_turns.json'))
PROMPT='''Extract every explicit, source-grounded fact from the turn. Return ONLY a JSON array.
Each item: {"subject":string,"predicate":string,"object":string,"speaker":string,"time":string|null,"negated":boolean,"modality":"asserted|cancelled|hypothetical|planned","source_quote":string,"confidence":0.0-1.0}.
Rules: use the named speaker, not "I"; resolve pronouns only when unambiguous; do not invent dates; mark plans/cancelled/hypothetical; every object must appear in the source quote; no commentary.
Turn date: {date}
Speaker: {speaker}
Source: {text}'''
start=ledger_total()['cost_usd']; out=[]
for i,t in enumerate(T):
 p=PROMPT.replace('{date}',str(t['date'])).replace('{speaker}',t['speaker']).replace('{text}',t['text'])
 r=chat('deepseek-v4.1-flash',[{'role':'user','content':p}],max_tokens=3000)
 out.append({'turn':t['turn'],'model':'deepseek-v4.1-flash','content':r.get('content') or '','prompt_tokens':r.get('prompt_tokens'),'completion_tokens':r.get('completion_tokens'),'cost':r.get('cost_usd')})
 if (i+1)%25==0: print(i+1,flush=True)
D=json.load(open(HERE/'results'/'real_extraction_raw.json')); D['candidate']=out
json.dump(D,open(HERE/'results'/'real_extraction_raw.json','w'),indent=1)
print('spend',round(ledger_total()['cost_usd']-start,4))
