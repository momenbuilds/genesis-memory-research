import time, json, subprocess, platform
from statistics import mean
from collections import defaultdict
from src.memory.filter import emit, predict, replay, update, suffix
from src.learning.alternatives import Alternatives
from benchmarks.generators.stream import stream


def run(mode, seed):
    start = time.perf_counter()
    alt, log = Alternatives(8), []
    p = {r:[1]*8 for r in (8,32,128)}
    m = defaultdict(list)
    for x,y,label in stream(seed,mode,192):
        pred = alt.read(x)
        for r in p:
            pred['C'+str(r)], prob = predict(p[r],x)
            m['brier'+str(r)].append((prob-y)**2)
        pred['F'], reads = suffix(log,x)
        for w in (8,16,32):
            pred['W'+str(w)] = replay(log[-w:],x)[0]
        for k,v in pred.items():
            m[k].append(int(v==y))
        m['errors'].append(int(pred['F']!=pred['C32']))
        m['reads'].append(reads)
        alt.record(x,label)
        log.append(emit(x,label))
        for r in p:
            p[r] = update(p[r],log[-1],r)
    return dict(seed=seed, mode=mode, seconds=time.perf_counter()-start,
                **{k:mean(v) for k,v in m.items()})


if __name__ == '__main__':
    with open('results/raw/screen.jsonl','x') as f:
        for mode in ('stable','drift','xor'):
            rows = [run(mode,seed) for seed in range(10,26)]
            for row in rows:
                row.update(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(), python=platform.python_version())
                print(json.dumps(row),file=f)
            print(mode, {k:round(mean(r[k] for r in rows),5) for k in rows[0] if k not in ('seed','mode','commit','python')})
