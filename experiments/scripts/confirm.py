import json, sys, subprocess, time, platform
from collections import Counter
from src.context.certificate import decide
from src.memory.filter import predict, update, replay, suffix, emit
from src.learning.alternatives import Alternatives
from benchmarks.datasets.movies import movies, SHA
from benchmarks.generators.stream import stream


def measure(rows, mode, unit):
    k = len(rows[0][0])
    p, log, alt = [1]*k, [], Alternatives(k)
    totals, hist = Counter(), Counter()
    for t,(x,y,observed) in enumerate(rows):
        if mode!='movies' or t:
            a = alt.read(x)
            a['C'], pr = predict(p,x)
            a['F'], n = decide(log,x)
            v1, old = suffix(log,x)
            totals['v1_error'] += int(v1!=a['C'])
            totals['v1_reads'] += old
            totals['brier'] += (pr-y)**2
            totals['full'] += t
            totals['reads'] += n
            totals['count'] += 1
            hist[n] += 1
            for w in (8,16,32):
                a['W'+str(w)] = replay(log[-w:],x)[0]
                totals['cost'+str(w)] += min(w,t)
            group = 'first' if t<8 else ('switch' if mode=='drift' and t%37<8 else 'later')
            totals[group+'_n'] += 1
            for name,v in a.items():
                totals[name] += int(v==y)
                totals['mismatch_'+name] += int(v!=a['C'])
                totals[group+'_'+name] += int(v==y)
            totals['harm'] += int(a['C']!=y and a['none']==y)
            totals['help'] += int(a['C']==y and a['none']!=y)
        alt.record(x,observed)
        log.append(emit(x,observed))
        p = update(p,log[-1],32)
    return dict(mode=mode, unit=unit, hist=hist, **totals)


if __name__=='__main__':
    info = dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                python=platform.python_version(), sha=SHA, protocol='02', model='fixed-share-32-9')
    with open('results/raw/confirm.jsonl','x') as out:
        for mode in ['drift','stable','xor','movies']:
            start=time.perf_counter()
            samples = (enumerate(movies(sys.argv[1])) if mode=='movies' else
                       ((seed,list(stream(seed,mode,256,6,.17,37))) for seed in range(5000,5128)))
            for unit, rows in samples:
                data=measure(rows,mode,unit)
                print(json.dumps(dict(**info,**data)),file=out)
            print(mode,time.perf_counter()-start,flush=True)
