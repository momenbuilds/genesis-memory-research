from src.evaluation.analyze import load,ci
from statistics import mean
import json,random
from pathlib import Path


def process():
    data=load('recurrence')
    stats={}
    for repeat in (True,False):
        rows=[r for r in data if r['repeat']==repeat]
        assert [r['seed'] for r in rows]==list(range(15000,15128))
        rng=random.Random(82)
        delta=[(r['early']['share']-r['early']['fixed'])/24 for r in rows]
        stats['ABABA' if repeat else 'ABCDE']=dict(
            delta=mean(delta),interval=ci([mean(rng.choices(delta,k=len(rows))) for _ in range(4000)]),
            seconds=sum(r['seconds'] for r in rows),
            **{m:{k:mean(r[m][k]/n for r in rows) for k in ('fixed','share','half')}
               for m,n in [('early',24),('acc',320)]})
    Path('results/statistics/recurrence.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    process()
