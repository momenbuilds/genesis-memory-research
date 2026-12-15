import sys,hashlib,itertools,json,time,random
from pathlib import Path
from phase7.assignment import bounds,answer
D=Path('phase7')
def case(seed,n,mode,verify=True):
    r=random.Random(seed)
    keys=list(range(n));r.shuffle(keys)
    group=set(r.sample(range(n),n//2))
    t=r.randrange(9*len(group)+1)
    rows=[];real=[]
    for i,k in enumerate(keys):
        v=r.randint(1,9)
        opts={k}
        if mode=='ring':opts.add(keys[(i+1)%n])
        if mode=='block':opts.update(keys[i//3*3:i//3*3+3])
        opts.update(j for j in keys if r.random()<(.35 if mode=='dev' else .12))
        vals={v}
        if r.random()<.25:vals.add(r.randint(1,9))
        real.append(([k],[v]))
        rows.append((sorted(opts),sorted(vals)))
    def timed(flag):
        start=time.perf_counter_ns()
        res=bounds(rows,group,flag)
        return res,time.perf_counter_ns()-start
    b,bt=timed(False)
    d,dt=timed(True)
    rec=dict(seed=seed,n=n,mode=mode,threshold=t,box=b,exact=d,box_ns=bt,exact_ns=dt)
    if not verify:return rec
    worlds=[]
    for perm in itertools.permutations(range(n)):
        if all(k in rows[i][0] for i,k in enumerate(perm)):
            a=[rows[i][1] for i,k in enumerate(perm) if k in group]
            worlds.extend(map(sum,itertools.product(*a)))
    assert d==(min(worlds),max(worlds))
    assert b[0]<=d[0]<=d[1]<=b[1]
    truth=sum(v[0] for (k,v) in real if k[0] in group)>=t
    point=worlds[0]>=t
    assert bounds(rows,group,closed=False) is None
    corrupted=[(ids,[0]) for ids,vals in rows]
    unsafe=answer(bounds(corrupted,group),t)!=truth
    relaxed=answer(b,t)
    exact=answer(d,t)
    assert exact is None or exact==truth
    for j in range(n+1):
        resolved=answer(bounds(real[:j]+rows[j:],group),t)
        if resolved is not None:break
    assert resolved==truth
    return dict(rec,rows=rows,group=sorted(group),real=real,point=point,truth=truth,conditional=exact,
                relaxed=relaxed,fallback_reads=j,worlds=len(worlds),corrupt_wrong=unsafe)
if __name__=='__main__':
    dev=sys.argv[1]=='dev'
    if dev:items=[case(i,4,'dev') for i in range(30)]
    else:
        key=bytes.fromhex((D/'seed.txt').read_text().strip())
        assert hashlib.sha256(key).hexdigest()==(D/'seed.sha256').read_text()
        rng=random.Random(key)
        items=[case(rng.getrandbits(64),6,m) for m in ('ring','block') for _ in range(120)]
        items.extend(case(rng.getrandbits(64),n,'block',False) for n in (8,16,32,64) for _ in range(15))
    with (D/('identity_'+sys.argv[1]+'.jsonl')).open('x') as f:
        for x in items:print(json.dumps(x),file=f)
    print(len(items))
