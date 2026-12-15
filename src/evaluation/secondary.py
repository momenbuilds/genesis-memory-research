from src.evaluation.analyze import load
from statistics import mean, median
import csv,json
from pathlib import Path


def write(name,items):
    with open('results/processed/'+name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]))
        w.writeheader()
        for row in items:
            w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})


def process():
    costs=load('cost')
    assert len(costs)==144
    rows=[]
    for case,k,n in sorted({(r['case'],r['k'],r['n']) for r in costs}):
        v=[r for r in costs if (r['case'],r['k'],r['n'])==(case,k,n)]
        assert len(v)==12 and all(not r['wrong']['suffix'] for r in v)
        rows.append(dict(case=case,k=k,n=n,reads=mean(r['reads'] for r in v),
                         **{m+'_us':median(r['ns'][m] for r in v)/1000 for m in v[0]['ns']},
                         **{m:median(r[m] for r in v) for m in ['encode_ns','build_ns','build_float_ns','state_bits','log_bits']},
                         **{m+'_err':sum(r['wrong'][m] for r in v) for m in v[0]['wrong']}))
    write('cost',rows)
    copies=load('copies')
    assert len(copies)==32
    write('copies',[dict(method=k,**{m:mean(r[m][k] for r in copies) for m in ('accuracy','brier')}) for k in copies[0]['accuracy']])
    screen=load('screen')
    assert len(screen)==48
    write('screen',[dict(mode=g,**{k:mean(r[k] for r in screen if r['mode']==g) for k in screen[0]
                                 if k not in ('seed','mode','commit','python')}) for g in ('drift','stable','xor')])
    bounds=load('bounds')
    assert len(bounds)==384
    rows=[]
    for c in (2,3,9):
        v=[r for r in bounds if r['cap']==c]
        for m in ('base','one','exact'):
            rows.append(dict(cap=c,method=m,mean_reads=mean(r['reads'][m] for r in v),
                             saving=1-sum(r['reads'][m] for r in v)/sum(r['reads']['base'] for r in v),
                             median_us=median(r['ns'][m] for r in v)/1000,
                             time_ratio=median(r['ns'][m] for r in v)/median(r['ns']['base'] for r in v)))
    write('bounds',rows)


if __name__=='__main__':
    process()
