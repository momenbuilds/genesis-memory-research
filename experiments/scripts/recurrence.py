import random,time,platform,subprocess,json
from collections import Counter
from experiments.scripts.transfer import LIB,MASKS,label,forecast


def run(seed,repeat):
    start=time.perf_counter()
    rng=random.Random(seed)
    inputs=rng.sample(range(1024),320)
    flips=[int(rng.random()<.1) for _ in inputs]
    rules=[(m,rng.randrange(2)) for m in rng.sample(MASKS[2],5)]
    schedule=[0,1,0,1,0] if repeat else [0,1,2,3,4]
    size=110
    strength={'fixed':0.,'share':1.,'half':.5}
    p={k:[1/size]*size for k in strength}
    slow=p.copy()
    acc,early=Counter(),Counter()
    for t,x in enumerate(inputs):
        y=label(x,rules[schedule[t//64]])
        noisy=y^flips[t]
        votes=[((x&m).bit_count()&1)^inv for m in LIB for inv in (0,1)]
        for k,s in strength.items():
            ok=int((forecast(p[k],votes)>=.5)==y)
            acc[k]+=ok
            if t>=128 and t%64<8:
                early[k]+=ok
            post=[u*(9 if b==noisy else 1) for u,b in zip(p[k],votes)]
            z=sum(post)
            post=[u/z for u in post]
            p[k]=[(31*u+s*v+(1-s)/size)/32 for u,v in zip(post,slow[k])]
            if s:
                slow[k]=[(127*v+u)/128 for u,v in zip(post,slow[k])]
            assert abs(sum(p[k])-1)<1e-10
    return dict(seed=seed,repeat=repeat,rules=rules,acc=acc,early=early,seconds=time.perf_counter()-start)


if __name__=='__main__':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    with open('results/raw/recurrence.jsonl','x') as f:
        for repeat in [True,False]:
            for seed in range(15000,15128):
                print(json.dumps(dict(commit=commit,python=platform.python_version(),**run(seed,repeat))),file=f)
