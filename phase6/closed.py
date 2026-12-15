from phase6.engine import execute
from phase6.v4 import solve
import random,json,itertools,subprocess
from collections import Counter

def test(seed):
    r=random.Random(seed)
    rows=[]
    for k in range(5):
        if r.random()<.12:continue
        for t in range(1+r.randrange(2)):
            v=r.randrange(5)
            rows.append((k,t,v,len(rows)))
            if r.random()<.4:rows.append(rows[-1])
            if r.random()<.1:rows.append((k,t,(v+1)%5,len(rows)))
    r.shuffle(rows)
    threshold=r.randint(1,20)
    domains=[]
    for k in range(5):
        times=[t for i,t,v,s in rows if i==k]
        values={v for i,t,v,s in rows if i==k and t==max(times)}
        domains.append(values if len(values)==1 else range(5))
    possible={sum(x)>=threshold for x in itertools.product(*domains)}
    out,interval,trace=execute(range(5),rows,threshold,True)
    assert out==(next(iter(possible)) if len(possible)==1 else None)
    assert execute(range(5),rows,threshold,False)[0] is None
    def last(seq):return sum({k:v for k,t,v,s in seq}.values())>=threshold
    answers=dict(raw=sum(x[2] for x in rows)>=threshold,arrival=last(rows),revision=last(sorted(rows,key=lambda x:x[1])),engine=out)
    return dict(seed=seed,threshold=threshold,rows=rows,interval=interval,answers=answers,
                unsafe={k:v is not None and possible!={v} for k,v in answers.items()})

def brute(seed):
    r=random.Random(seed)
    w=[r.random() for i in range(8)]
    b=r.randint(1,8)
    g=[0]*3+[1]*5
    def value(bits):
        a=sum(u*v for u,v in zip(bits,w))
        for length,c in [(2,.48),(3,.30)]:
            for i in range(length-1,8):
                j=i+1-length
                if g[i]==g[j] and all(bits[j:i+1]):a+=c*max(w[i],w[j])
        return a
    opt=max(value(x) for x in itertools.product((0,1),repeat=8) if sum(x)<=b)
    assert abs(opt-solve(range(8),g,w,b)[0])<1e-10

if __name__=='__main__':
    for i in range(100):brute(i)
    items=[test(i) for i in range(16000,16200)]
    with open('phase6/closed.jsonl','x') as f:
        for x in items:print(json.dumps(x),file=f)
    print('unsafe',Counter(k for x in items for k,v in x['unsafe'].items() if v),'resolved',sum(x['answers']['engine'] is not None for x in items))
