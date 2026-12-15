import os,json,glob,random,threading,hashlib,subprocess
from pathlib import Path
from experiments.scripts import lmeval_p5 as p,lmeval_eval as ev
from src.llm import cache,explabs as api
from concurrent.futures import ThreadPoolExecutor
D=Path('phase6')
def data():
    raw=Path(os.getenv('LME','../LongMemEval/data/longmemeval_s_cleaned.json')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==json.load(open(p.SPLIT))['sha256']
    return json.loads(raw)
def splits(rows):
    used={json.loads(l)['question_id'] for f in glob.glob('results/raw/lmeval*.jsonl') for l in open(f)}
    for f in glob.glob('results/statistics/lmeval_split*.json'):
        for v in json.load(open(f)).values():
            if isinstance(v,list):
                used.update(rows[i]['question_id'] for i in v if type(i)==int)
    rng=random.Random(612)
    dev=json.load(open(p.SPLIT))['p5dev']
    pool=[i for i,d in enumerate(rows) if d['question_id'] not in used]
    rng.shuffle(pool)
    def sample(s,n):
        a=[i for i in s if rows[i]['question_type']=='multi-session'][:n]
        b=[i for i in s if rows[i]['question_type']!='multi-session'][:n]
        return a+b
    return dict(dev=sample(dev,6),test=sample(pool,24),prior_ids=len(used))
lock=threading.Lock()
api.BUDGET_USD=4.25
original=api._post
def guarded(url,payload,tries=1):
    assert payload['model'] in (p.READER,p.EMBED_MODEL,'deepseek-v4.1-flash')
    assert len(json.dumps(payload).encode())<1800000
    api._guard(.15)
    for attempt in range(4):
        try: return original(url,payload,tries=1)
        except RuntimeError as e:
            if '429' not in str(e) or attempt==3:
                print('request failed',type(e).__name__,[i for i in ('429','500','502','503','504','timeout') if i in str(e)],flush=True)
                raise
            import time
            time.sleep(6*(attempt+1))
api._post=guarded
def evaluate(i,d,arm,ctx,sel):
    answer,r=p.ask(d['question'],d['question_date'],ctx,512,True)
    assert answer
    yes,j=ev.judge(d['question_type'],d['question'],d['answer'],answer,'_abs' in d['question_id'])
    assert (j['content'] or '').strip().lower().strip('.') in ('yes','no')
    ss={d['haystack_session_ids'][s] for s,t in sel}
    gold=set(d['answer_session_ids'])
    pos={(s,t) for s,h in enumerate(d['haystack_sessions']) for t,x in enumerate(h) if x.get('has_answer')}
    return dict(idx=i,id=d['question_id'],arm=arm,type=d['question_type'],ok=int(yes),sessions=int(gold<=ss) if gold else None,turns=int(pos<=set(sel)) if pos else None,selected=sel,input=r['prompt_tokens'],output=r['completion_tokens'],judge_tokens=j['prompt_tokens']+j['completion_tokens'],finish=r['finish_reason'],hash=hashlib.sha256(answer.encode()).hexdigest(),reader=r['model'],judge=j['model'])
def run(tag,fn,workers=4):
    rows=data()
    split=json.load(open(D/'split.json'))
    path=D/(tag+'.jsonl')
    done={(r['idx'],r['arm']) for r in map(json.loads,path.open())} if path.exists() else set()
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    def work(i):
        try:
            for name,ctx,sel in fn(rows[i]):
                if (i,name) in done:continue
                try:r=evaluate(i,rows[i],name,ctx,sel)
                except Exception as e:
                    print(i,name,type(e).__name__,getattr(e,'code',''),flush=True)
                    continue
                with lock:
                    with path.open('a') as out: print(json.dumps(dict(r,revision=rev)),file=out)
        except Exception as e:print(i,type(e).__name__,getattr(e,'code',''),flush=True)
    with ThreadPoolExecutor(workers) as pool:list(pool.map(work,split['test' if tag=='test' else 'dev']))
    print(cache.ledger_total()['cost_usd'])
def full(d,idx):
    return p.fmt_sessions(d['haystack_sessions'],d['haystack_dates'],sorted(idx)),[(s,t) for s in sorted(idx) for t in range(len(d['haystack_sessions'][s]))]
if __name__=='__main__':
    a=splits(data())
    print(a)
    with open(D/'split.json','x') as f:json.dump(a,f)
