"""Temporal index persisted outside the release. Only public conversation turns sent."""
import json,hashlib,os,time,threading,subprocess,re,sys
from pathlib import Path
from datetime import datetime,date,timedelta
from concurrent.futures import ThreadPoolExecutor
from src.llm import explabs as api,cache
P=Path('phase7')
W=Path(os.getenv('GENESIS7_DIR','../.genesis-cache'))
M='deepseek-v4.1-flash-1214-uncensored'
E='text-embedding-3-small'
limit=1.532592185+.495
mutex=threading.Lock()
pending=0
orig=api._post
def post(url,payload,tries=1):
    global pending
    model=payload['model']
    assert model in (M,E)
    reserve=((len(json.dumps(payload).encode())+500)*(.225 if model==M else .02)+payload.get('max_tokens',0)*.9)/1e6
    with mutex:
        if cache.ledger_total()['cost_usd']+pending+reserve>limit:raise RuntimeError('pilot budget')
        pending+=reserve
    try:
        res=orig(url,payload,tries=1)
    except Exception:
        raise
    with mutex:
        pending-=reserve
        usage=res.get('usage',{})
        pending+=max(0.,float(usage.get('cost') or 0)-reserve)
        with open(W/'p7usage.jsonl','a') as f:
            print(json.dumps(dict(payload=cache._key('request',payload),model=model,pt=usage.get('prompt_tokens'),ct=usage.get('completion_tokens'),cost=usage.get('cost'))),file=f)
    return res
api._post=post
api.BUDGET_USD=limit-.02
def chat(msg,n):
    r=api.chat(M,[dict(role='user',content=msg)],max_tokens=n,temperature=0.,reasoning='none')
    return (r['content'] or '').strip(),dict(pt=r['prompt_tokens'],ct=r['completion_tokens'],finish=r['finish_reason'],cached=r['cached'],usd=r['cost_usd'])
def data():
    b=(W/'locomo7.json').read_bytes()
    assert hashlib.sha256(b).hexdigest()=='79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4'
    return json.loads(b)[:3]
def raw(d):
    c=d['conversation']
    for s in sorted(int(k[8:]) for k in c if re.fullmatch('session_[0-9]+',k)):
        k='session_'+str(s)
        day=datetime.strptime(c[k+'_date_time'].split(' on ')[-1],'%d %B, %Y').date().isoformat()
        yield s,day,{str(t['dia_id']):t['speaker']+': '+t['text'] for t in c[k]}
def index(item):
    i,(s,day,turns)=item
    path=W/f'p7_{i}_{s}.json'
    if path.exists():return
    msg=('Compile dated events, plans, states or changes from this chat. Reference day '+day+
         '. Return only JSON array of [source turn ID, person, short event description, possible date strings]. '
         'Last field is an array of alternatives like ["2022-01-21"], ["2022-01"], ["2022"], ["-1d"] for yesterday, or ["unknown"]. '
         'Use actual event time, not mention time. Include ambiguous alternatives, never invent an exact day. Use the exact turn ID.\n'+json.dumps(turns))
    answer,usage=chat(msg,1400)
    try:parsed=json.loads(answer[answer.index('['):answer.rindex(']')+1])
    except Exception:parsed=[]
    facts=[x for x in parsed if isinstance(x,list) and len(x)==4 and str(x[0]) in turns and isinstance(x[3],list) and all(type(y)==str for y in x[:3]+x[3])]
    path.write_text(json.dumps(dict(day=day,session=s,sources=turns,events=facts,usage=usage)))
def pool(fn,items):
    def one(x):
        try:fn(x)
        except Exception as e:print('error',str(x[0])[:3],type(e).__name__,getattr(e,'code',''),flush=True)
    with ThreadPoolExecutor(4) as ex:list(ex.map(one,items))
    print(cache.ledger_total()['cost_usd'])
if __name__=='__main__':
    pool(index,[(i,v) for i,d in enumerate(data()) for v in raw(d)])
