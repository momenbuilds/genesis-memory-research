from phase6.common import p,api,D,run,cache,ThreadPoolExecutor
from phase6.frozen import systems
from phase6 import short
import json,subprocess,shutil,threading
paid='deepseek-v4.1-flash-1214-uncensored'
old=p.ask
def routed(*args,**kwargs):
    return old(*args,**kwargs,reader=paid)
p.ask=routed
p.READER=paid
guard=api._post
mutex=threading.Lock()
reserved=0
base=cache.ledger_total()['cost_usd']
def metered(url,payload,tries=1):
    global reserved
    model=payload['model']
    assert model in (paid,'deepseek-v4.1-flash',p.EMBED_MODEL)
    pin,pout=api.PRICES.get(model,(.02,0))
    amount=(pin*(len(json.dumps(payload).encode())+256)+pout*payload.get('max_tokens',0))/1e6
    with mutex:
        if max(base+reserved,cache.ledger_total()['cost_usd'])+amount>4.70:raise ValueError('budget')
        reserved+=amount
    return api_original(url,payload,tries=1)
from phase6.common import original as api_original
api._post=metered
def seed_grid():
    partial=list(map(json.loads,(D/'test_free_partial.jsonl').open()))
    counts={}
    for x in partial:counts.setdefault(x['idx'],set()).add(x['arm'])
    if not (D/'test.jsonl').exists():
        with (D/'test.jsonl').open('x') as f:
            for row in partial:
                if len(counts[row['idx']])==9:print(json.dumps(row),file=f)
def resume():
    seed_grid()
    done={}
    for x in map(json.loads,(D/'test.jsonl').open()):done.setdefault(x['id'],set()).add(x['arm'])
    def missing(d):
        if len(done.get(d['question_id'],()))<9:yield from systems(d)
    run('test',missing,5)
def labels():
    short.rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    short.path=D/'short.jsonl'
    done={x['seed'] for x in map(json.loads,short.path.open())} if short.path.exists() else set()
    with ThreadPoolExecutor(3) as pool:list(pool.map(short.probe,sorted(set(range(16240,16280))-done)))
if __name__=='__main__':
    resume()
    labels()
    print(cache.ledger_total()['cost_usd'])
