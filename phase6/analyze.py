import json,math,random,csv
from pathlib import Path
from statistics import mean
from collections import Counter
from phase6.common import D,data

def components(ids,key):
    sets=[]
    for i in ids:
        a={i}
        for s in sets[:]:
            if any(key[i]&key[j] for j in s):
                a.update(s)
                sets.remove(s)
        sets.append(a)
    return [sorted(x) for x in sets]

def interval(diff,clusters):
    if len(clusters)<2:return None
    rng=random.Random(612)
    values=[(sum(diff[i] for i in c),len(c)) for c in clusters]
    sims=[]
    for _ in range(5000):
        a,b=zip(*rng.choices(values,k=len(values)))
        sims.append(sum(a)/sum(b))
    sims.sort()
    return [sims[125],sims[4874]]

def compare(a,b,ids,keys):
    diff={i:a[i]['ok']-b[i]['ok'] for i in ids}
    w,l=list(diff.values()).count(1),list(diff.values()).count(-1)
    p=min(1.,2*sum(math.comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l))
    out=dict(n=len(ids),wins=w,loss=l,delta=mean(diff.values()),sign_p=p,
             input_ratio=sum(a[i]['input'] for i in ids)/sum(b[i]['input'] for i in ids),
             total_ratio=sum(a[i]['input']+a[i]['output'] for i in ids)/sum(b[i]['input']+b[i]['output'] for i in ids),
             excluding373=mean(x for i,x in diff.items() if i!=373))
    for name,c in keys.items():
        out[name]=dict(nclusters=len(c),largest=max(map(len,c)),ci=interval(diff,c))
    return out

def group(rs,sel,name,scope):
    sub=[rs[i] for i in sel]
    if not sub:return
    def avg(k):
        v=[r[k] for r in sub if r[k]!=None]
        return mean(v) if v else None
    return dict(arm=name,scope=scope,n=len(sel),correct=sum(x['ok'] for x in sub),
                accuracy=avg('ok'),input=avg('input'),output=avg('output'),
                sessions=avg('sessions'),turns=avg('turns'),judge=avg('judge_tokens'),
                trunc=sum(x['finish']=='length' for x in sub))

def process():
    import sys
    rows=None if '--offline' in sys.argv else data()
    split=json.load(open(D/'split.json'))
    stats={}
    table=[]
    for tag in ['oracle','dev','test']:
        arms={}
        for fn in ([tag,'candidate'] if tag=='dev' else [tag]):
            for r in map(json.loads,open(D/(fn+'.jsonl'))):
                i=r['idx']
                assert rows is None or r['id']==rows[i]['question_id']
                bucket=arms.setdefault(r['arm'],{})
                assert i not in bucket
                bucket[i]=r
        ids=split['test' if tag=='test' else 'dev']
        assert len(arms)==(3 if tag=='oracle' else 9) and all(set(x)==set(ids) for x in arms.values())
        for a,b in sorted(arms.items()):
            routes=sorted(set(x['reader'] for x in b.values()))
            subsets=[('free' if r.endswith(':free') else 'paid',[i for i in ids if b[i]['reader']==r]) for r in routes] if tag=='test' else []
            for scope,sel in subsets+[('all',ids),('multi',[i for i in ids if b[i]['type']=='multi-session']),
                              ('single',[i for i in ids if b[i]['type'].startswith('single')]),
                              ('temporal',[i for i in ids if b[i]['type']=='temporal-reasoning']),
                              ('update',[i for i in ids if b[i]['type']=='knowledge-update']),
                              ('abstain',[i for i in ids if '_abs' in b[i]['id']])]:
                if sel:table.append(dict(tag=tag,**group(b,sel,a,scope)))
        if tag=='test':
            assert all(len({b[i]['reader'] for b in arms.values()})==1 for i in ids)
            for field in ['answer_session_ids','haystack_session_ids']:
                if rows is None:continue
                keys={i:set(rows[i][field]) for i in ids}
                groups=components(ids,keys)
                (D/(field+'.json')).write_text(json.dumps(groups))
            clusters={f:json.load(open(D/(f+'.json'))) for f in ('answer_session_ids','haystack_session_ids')}
            clusters['question']=[[i] for i in ids]
            for a,b in [('v4','h10'),('v4','unary'),('turn20','h10'),('hier20','turn20'),('aggregate','h10')]:
                stats[a+'-'+b]=compare(arms[a],arms[b],ids,clusters)
    for contrast in ('v4-h10','v4-unary'):
        entry=stats[contrast]
        entry['bonferroni_p']=min(1,2*entry['sign_p'])
    with open(D/'summary.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=table[0])
        w.writeheader()
        w.writerows(table)
    (D/'paired.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':process()
