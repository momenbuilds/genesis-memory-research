from src.evaluation.analyze import load
from src.evaluation.secondary import write
from statistics import median,mean
from collections import Counter
import json
from pathlib import Path


def process():
    data=load('edits')
    assert len(data)==64
    summary=Counter()
    for item in data:
        assert len(item['cases'])==56
        summary.update(item['subsets'])
    stats={'subsets':dict(summary),'warm_bytes':median(d['warm_bytes'] for d in data),
           'log_bytes':median(d['log_bytes'] for d in data),
           'cache_bytes':{k:median(d['cache_bytes'][k] for d in data) for k in ('1','16','64')},
           'build_ns':median(d['build_ns'] for d in data)}
    Path('results/statistics/edits.json').write_text(json.dumps(stats,indent=2)+'\n')
    a=[]
    for age in (1,16,128,256):
        for q in (1,16):
            for m in ('full','stale','cp1','cp16','cp64','suffix','lazy'):
                v=[r for d in data for r in d['cases'] if (r['age'],r['queries'],r['method'])==(age,q,m)]
                assert len(v)==64
                a.append(dict(age=age,queries=q,method=m,mean_reads=mean(r['reads'] for r in v),
                              errors=sum(r['errors'] for r in v),n=q*64,us=median(r['ns'] for r in v)/1000,
                              p95_us=sorted(r['ns'] for r in v)[60]/1000))
    write('edits',a)


if __name__=='__main__':
    process()
