import random,time,platform,subprocess,json
from collections import Counter,deque
from statistics import mean
from heapq import nsmallest

MASKS={k:[m for m in range(1024) if m.bit_count()==k] for k in (1,2,3)}
LIB=MASKS[1]+MASKS[2]


def label(x,rule):
    m,inv=rule
    return ((x&m).bit_count()&1)^inv


def forecast(weights,v):
    return sum(w for w,z in zip(weights,v) if z)/sum(weights)


def step(weights,v,y):
    q=[a*(9 if b==y else 1) for a,b in zip(weights,v)]
    k=len(q)
    scale=31/(32*sum(q))
    return [a*scale+1/(32*k) for a in q]


def run(seed,family):
    start=time.perf_counter()
    rng=random.Random(seed)
    inputs=rng.sample(range(1024),256)
    flips=[int(rng.random()<.1) for x in inputs]
    rules=[(m,rng.randrange(2)) for m in rng.sample(MASKS[family],3)]
    rules.insert(2,rules[0])
    weights={k:[1/k]*k for k in (20,110)}
    history=[]
    scores={k:[0.]*110 for k in ('A110','D110','D16')}
    recent=deque()
    acc=Counter()
    losses=Counter()
    phases=[Counter() for _ in range(8)]
    for t,x in enumerate(inputs):
        y=label(x,rules[t//64])
        noisy=y^flips[t]
        votes=[((x&m).bit_count()&1)^inv for m in LIB for inv in (0,1)]
        pred={'none':1,'last':history[-1][1] if history else 1}
        best=nsmallest(8,(((x^h).bit_count(),-i,z) for i,(h,z) in enumerate(history)))
        pred['near']=int(2*sum(z for _,_,z in best)>=len(best))
        for k,p in weights.items():
            pr=forecast(p,votes)
            pred['C'+str(k)]=int(pr>=.5)
            losses['C'+str(k)]+=(pr-y)**2
        for k,s in scores.items():
            pred[k]=votes[max(range(110),key=s.__getitem__)]
        for k,b in pred.items():
            acc[k]+=int(b==y)
            j=t%64
            if j<8 or j>=32:
                phases[2*(t//64)+int(j>=32)][k]+=int(b==y)
        history.append((x,noisy))
        for k in weights:
            weights[k]=step(weights[k],votes,noisy)
        signs=[1 if v==noisy else -1 for v in votes]
        recent.append(signs)
        drop=recent.popleft() if len(recent)>16 else [0]*110
        for i,s in enumerate(signs):
            scores['A110'][i]=.9*scores['A110'][i]+s
            scores['D110'][i]+=s
            scores['D16'][i]+=s-drop[i]
    return dict(seed=seed,family=family,rules=rules,acc=acc,phases=phases,brier=losses,seconds=time.perf_counter()-start)


if __name__=='__main__':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    with open('results/raw/transfer.jsonl','x') as f:
        for family in [1,2,3]:
            for seed in range(14000,14096):
                print(json.dumps(dict(commit=commit,python=platform.python_version(),**run(seed,family))),file=f)
