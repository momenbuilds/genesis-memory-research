from src.context.bounded import bounded
from src.context.certificate import decide
from src.memory.filter import emit,replay
from benchmarks.generators.stream import stream
from experiments.scripts.cost import timed
import json,platform,statistics,random,subprocess


def bench(seed,cap):
    events=list(stream(seed,'drift',129))
    log=[emit(z,v,cap) for z,_,v in events[:-1]]
    x=events[-1][0]
    a=replay(log,x)[0]
    methods={'base':lambda:decide(log,x),'one':lambda:bounded(log,x,cap,depth=1),
             'exact':lambda:bounded(log,x,cap)}
    times={m:[] for m in methods}
    reads={}
    rng=random.Random(seed)
    for _ in range(3):
        for m in rng.sample(list(methods),len(methods)):
            (b,n),ns=timed(methods[m])
            assert a==b
            reads[m]=n
            times[m].append(ns)
    assert reads['base']>=reads['one']>=reads['exact']
    return dict(seed=seed,cap=cap,reads=reads,ns={m:statistics.median(t) for m,t in times.items()})


if __name__=='__main__':
    meta=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              python=platform.python_version())
    with open('results/raw/bounds.jsonl','x') as out:
        for cap in [2,3,9]:
            for seed in range(11000,11128):
                print(json.dumps(dict(**meta,**bench(seed,cap))),file=out)
