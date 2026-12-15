"""Recompute the frozen comparisons, resampling independent clusters."""
import json, random, math, csv
from statistics import mean
from collections import Counter,defaultdict
from pathlib import Path

METHODS='none last recent A B C D E F W8 W16 W32'.split()


def load(name):
    return [json.loads(line) for line in Path('results/raw/'+name+'.jsonl').read_text().splitlines()]


def ci(v):
    z=sorted(v)
    return [z[int(.025*len(z))],z[math.ceil(.975*len(z))-1]]


def analyze(rows):
    total, hist = Counter(),Counter()
    for r in rows:
        assert sum(r['hist'].values())==r['count']
        assert sum(int(i)*n for i,n in r['hist'].items())==r['reads']
        assert r['C']-r['none']==r['help']-r['harm']
        assert r['reads']<=r['v1_reads']<=r['full']
        assert all(r[m]==sum(r.get(g+'_'+m,0) for g in ['first','switch','later']) for m in METHODS)
        assert r['F']==r['C'] and not r['mismatch_F'] and not r['v1_error']
        hist.update({int(k):v for k,v in r['hist'].items()})
        total.update({k:v for k,v in r.items() if isinstance(v,(int,float))})
    n=total['count']
    rng=random.Random(291)
    boot=defaultdict(list)
    values=[(r['reads'],r['full'],r['count'],r['C']-r['A'],r['C']-r['W16']) for r in rows]
    for _ in range(4000):
        a,b,c,d,e=map(sum,zip(*rng.choices(values,k=len(rows))))
        boot['saving'].append(1-a/b)
        boot['C-A'].append(d/c)
        boot['C-W16'].append(e/c)
    out=dict(units=len(rows),n=n, saving=1-total['reads']/total['full'],
             ci={k:ci(v) for k,v in boot.items()},
             mean={k:total[k]/n for k in ['reads','full','v1_reads','cost8','cost16','cost32','brier','harm','help']},
             p95=sorted(hist.elements())[math.ceil(.95*n)-1],maximum=max(hist),
             accuracy={k:total[k]/n for k in METHODS},disagree={k:total['mismatch_'+k] for k in METHODS},
             phases={g:{k:total[g+'_'+k]/total[g+'_n'] for k in METHODS} for g in ['first','switch','later'] if total[g+'_n']})
    return out


def summary():
    data=defaultdict(list)
    for row in load('confirm'):
        data[row['mode']].append(row)
    assert set(data)=={'stable','drift','xor','movies'}
    for mode, rows in data.items():
        if mode!='movies':
            assert [r['unit'] for r in rows]==list(range(5000,5128))
    return {k:analyze(v) for k,v in data.items()}


def reader():
    episodes=defaultdict(dict)
    for r in load('reader'):
        assert r['correct']==int(r['raw'].strip()==str(r['label']))
        assert 9000<=r['seed']<9064
        assert r['condition'] in ('none','all','last8','suffix','sample')
        assert r['condition'] not in episodes[r['seed']]
        assert r['valid']==int(r['raw'].strip() in ('0','1'))
        episodes[r['seed']][r['condition']]=r
    assert sorted(episodes)==list(range(9000,9000+len(episodes)))
    assert len({r['digest'] for e in episodes.values() for r in e.values()})==1
    for e in episodes.values():
        assert len({(r['label'],r['filter'],r['n']) for r in e.values()})==1
    done=[e for e in episodes.values() if len(e)==5]
    out=dict(complete=len(done),partial=len(episodes)-len(done),unattempted=64-len(episodes))
    rng=random.Random(291)
    for k in ('all','suffix','last8','sample','none'):
        diffs=[e[k]['correct']-e['all']['correct'] for e in done]
        out[k]={v:mean(e[k][v] for e in done) for v in ('input','output','correct','valid','chars','ns')}
        out[k]['predictions']=dict(Counter(e[k]['raw'].strip() for e in done))
        out[k]['changed']=sum(e[k]['raw'].strip()!=e['all']['raw'].strip() for e in done)
        out[k]['delta_ci']=ci([mean(rng.choices(diffs,k=len(done))) for _ in range(4000)])
    out['filter']=mean(int(e['all']['filter']==e['all']['label']) for e in done)
    return out


if __name__=='__main__':
    import sys
    name=sys.argv[1]
    out={'reader':reader,'confirm':summary}[name]()
    Path('results/statistics/'+name+'.json').write_text(json.dumps(out,indent=2)+'\n')
    if name=='confirm':
        with open('results/processed/methods.csv','w') as f:
            w=csv.writer(f)
            w.writerow(['population','method','accuracy','disagreements_with_C','n'])
            for mode,r in out.items():
                for m in METHODS:
                    w.writerow([mode,m,r['accuracy'][m],r['disagree'][m],r['n']])
    print(json.dumps(out if name=='reader' else {k:{a:b for a,b in r.items() if a!='phases'} for k,r in out.items()}))
