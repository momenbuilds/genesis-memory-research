import json,platform,random,subprocess
from benchmarks.generators.stream import stream
from src.memory.filter import emit,predict
from src.compression.majority import batch
from experiments.scripts.cost import timed,cache


def run(seed,bits,noise):
    events=list(stream(seed,'drift',384,bits,noise))
    log=[emit(x,o) for x,_,o in events[:256]]
    k=bits*2
    p=cache(log,k)
    rng=random.Random(seed)
    records=[]
    for n in [1,16,128]:
        xs=[x for x,_,_ in events[256:256+n]]
        def answer(state):
            return [predict(state,x)[0] for x in xs]
        ref=answer(p)
        for name in rng.sample(['individual','memo','majority','full','warm'],5):
            if name in ('full','warm'):
                answers,ns=timed(lambda:answer(p if name=='warm' else cache(log,k)))
                distinct=calls=0 if name=='warm' else len(log)
                j=None
            else:
                (answers,distinct,calls,j),ns=timed(lambda:batch(log,xs,name))
            assert ref==answers
            records.append(dict(n=n,method=name,distinct=distinct,calls=calls,ns=ns,
                                hit=j is not None,errors=sum(a!=b for a,b in zip(ref,answers))))
    return dict(seed=seed,bits=bits,noise=noise,cases=records)


if __name__=='__main__':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    with open('results/raw/batch.jsonl','x') as f:
        for bits in [4,16]:
            for noise in [.1,.3]:
                for seed in range(13000,13064):
                    print(json.dumps(dict(commit=commit,python=platform.python_version(),**run(seed,bits,noise))),file=f)
