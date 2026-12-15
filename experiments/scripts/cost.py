import sys,json,subprocess,platform,time,random,statistics
from src.memory.filter import emit, update, predict, replay
from src.context.certificate import decide
from benchmarks.generators.stream import stream


def float_state(log,k):
    p=[1/k]*k
    for e in log:
        q=[a*b for a,b in zip(p,e)]
        factor=(31/32)/sum(q)
        p=[factor*a+1/(32*k) for a in q]
    return p


def cache(log,k):
    p=[1]*k
    for e in log:
        p=update(p,e,32)
    return p


def timed(fun):
    start=time.perf_counter_ns()
    result=fun()
    return result,time.perf_counter_ns()-start


def cost(seed,bits,n,case):
    data=list(stream(seed,'drift',n+1,bits))
    x=data[-1][0]
    k=len(x)
    log,encode=timed(lambda: [emit(z,o) if case=='drift' else (1,)*k for z,y,o in data[:-1]])
    p,build=timed(lambda: cache(log,k))
    q,approx=timed(lambda: float_state(log,k))
    a=predict(p,x)[0]
    funcs={'full':lambda:replay(log,x)[0], 'suffix':lambda:decide(log,x)[0],
           'W16':lambda:replay(log[-16:],x)[0], 'warm':lambda:predict(p,x)[0],
           'warm_float':lambda:predict(q,x)[0], 'full_float':lambda:predict(float_state(log,k),x)[0]}
    rng=random.Random(seed)
    times={m:[] for m in funcs}
    bad={}
    for _ in range(3):
        for m in rng.sample(list(funcs),len(funcs)):
            b,elapsed=timed(funcs[m])
            bad[m]=int(b!=a)
            times[m].append(elapsed)
    assert not bad['suffix'] and not bad['full']
    return dict(seed=seed,case=case,n=n,k=k,reads=decide(log,x)[1],encode_ns=encode,
                build_ns=build,build_float_ns=approx,log_bits=n*k,state_bits=sum(v.bit_length() for v in p),
                wrong=bad,ns={m:statistics.median(v) for m,v in times.items()})


def copies(seed):
    rng=random.Random(seed+10000)
    names=('base','repeated','dedup','four_copies','independent')
    states={name:[1]*8 for name in names}
    acc={name:0 for name in names}
    brier=acc.copy()
    for x,y,o in stream(seed,'drift',192):
        more=[emit(x,y^int(rng.random()<.1)) for _ in range(3)]
        e=emit(x,o)
        repeat=5 if rng.random()<.1 else 1
        for name,p in states.items():
            a,pr=predict(p,x)
            acc[name]+=int(a==y)
            brier[name]+=(pr-y)**2
            l=e
            if name=='four_copies':
                l=[v**4 for v in e]
            if name=='independent':
                l=[a*b*c*d for a,b,c,d in zip(e,*more)]
            for _ in range(repeat if name=='repeated' else 1):
                states[name]=update(states[name],l,32)
    assert states['base']==states['dedup']
    return dict(seed=seed,accuracy={k:v/192 for k,v in acc.items()},brier={k:v/192 for k,v in brier.items()})


if __name__=='__main__':
    meta=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              python=platform.python_version(),hardware=platform.machine())
    with open('results/raw/cost.jsonl','x') as f:
        for case in ['drift','neutral']:
            for bits in [4,16]:
                for n in [32,256,1024]:
                    for seed in range(7000,7012):
                        print(json.dumps(dict(**meta,**cost(seed,bits,n,case))),file=f)
    with open('results/raw/copies.jsonl','x') as f:
        for seed in range(3000,3032):
            print(json.dumps(dict(**meta,**copies(seed))),file=f)
