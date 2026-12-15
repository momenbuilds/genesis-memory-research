from src.evaluation.analyze import load,ci
from src.evaluation.secondary import write
from statistics import mean
import json,random
from pathlib import Path


def process():
    data=load('transfer')
    out=[]
    stats={}
    for family in (2,1,3):
        rng=random.Random(81)
        rows=[r for r in data if r['family']==family]
        assert [r['seed'] for r in rows]==list(range(14000,14096))
        delta=[(r['acc']['C110']-r['acc']['C20'])/256 for r in rows]
        stats[family]=dict(delta=mean(delta),interval=ci([mean(rng.choices(delta,k=len(rows))) for _ in range(4000)]),
                           seconds=sum(r['seconds'] for r in rows))
        for k in rows[0]['acc']:
            out.append(dict(family=family,method=k,accuracy=mean(r['acc'][k]/256 for r in rows),
                            brier=mean(r['brier'][k]/256 for r in rows) if k in rows[0]['brier'] else '',
                            **{f'b{i//2+1}_'+('late' if i%2 else 'early'):
                               mean(r['phases'][i][k]/(32 if i%2 else 8) for r in rows) for i in range(8)}))
    write('transfer',out)
    Path('results/statistics/transfer.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    process()
