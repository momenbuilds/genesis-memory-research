"""Offline generated Python repositories. Only locally authored templates are executed."""
import csv, hashlib, json, math, platform, random, re, statistics, sys, tempfile, time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
METHODS=['empty','recent','bm25','utility','file','exec','no_revision','no_failures']
FAMILIES=['retry','identifier','page']
CHOICES={
 'retry':['2 ** n','n + 1','2 * n','n * n'],
 'identifier':["'id:' + str(n)","str(n).zfill(5)","'ID-' + str(n)","str(n) + '-id'"],
 'page':['min(5,n)','min(10,n)','min(20,n)','min(30,n)']}
APIS=['def package(value, bias): return (bias, value)\n',
      'def package(*, data, offset): return (offset, data)\n']
PROBES=(1,4,35)
FIXTURES=(0,2,3,6,11,21,31)

def expected(f,i,n):
    if f=='retry':
        return (1<<n,1+n,n+n,pow(n,2))[i]
    if f=='identifier':
        return ('id:%d'%n,'%05d'%n,'ID-%d'%n,'%d-id'%n)[i]
    cap=(5,10,20,30)[i]
    return n if n<cap else cap

def source(f,i,name,bias,api):
    expr=CHOICES[f][i]
    call=f'package({expr}, {bias})' if api==0 else f'package(data={expr}, offset={bias})'
    return f'def {name}(n):\n    return {call}\n'

def load(code,name,binding):
    ns=dict(binding)
    exec(compile(code,name+'.py','exec'),ns)
    return ns[name]

def world(seed):
    rng=random.Random(seed)
    answer={f:rng.randrange(4) for f in FAMILIES}
    rev=Counter()
    for visit,repo in enumerate('ABACBDCA'):
        changed={4:['retry','identifier'],6:['page']}.get(visit,[])
        for f in changed:
            answer[f]=(answer[f]+rng.randrange(1,4))%4
            rev[f]+=1
        for j in range(2):
            for f in FAMILIES:
                yield dict(visit=visit,repo=repo,f=f,rev=rev[f],api=int(2<=visit<5),
                           switched=f in changed,module=j,bias=rng.randrange(10000,100000),
                           order=rng.sample(range(4),4)),answer[f]

def tok(s):
    return re.findall(r'\w+|[^\w\s]',s)

def label(r):
    return f"{r['f']} {r['repo']} revision{r['rev']}"

def bm25(records,q):
    words=[label(r).split() for r in records]
    n=len(words)
    weights={w:math.log((n+1)/(.5+sum(w in doc for doc in words))) for w in label(q).split()}
    # Equal-length records, binary terms, recency tie-break.
    return sorted(records[::-1],key=lambda r:sum(weights.get(w,0) for w in label(r).split()),reverse=True)[:4]

def choose(method,q,records,code,name,binding):
    same=[r for r in reversed(records) if r['f']==q['f']]
    active=[r for r in same if r['rev']==q['rev']]
    priority=dict.fromkeys(q['order'],0)
    used=[]
    probes=0
    if method in ('bm25','recent'):
        used=bm25(records,q) if method=='bm25' else records[-4:][::-1]
        ok=next((r for r in used if r['ok'] and r['f']==q['f']),None)
        if ok:
            priority[ok['i']]=1
    elif method=='utility':
        used=same
        for i in priority:
            hits=[r['ok'] for r in same if r['i']==i]
            priority[i]=(1+sum(hits))/(2+len(hits))
    elif method!='empty':
        ok=next((r for r in (same if method=='no_revision' else active) if r['ok']),None)
        if method!='no_failures':
            failures={}
            for r in active:
                if not r['ok']:
                    failures.setdefault(r['i'],r)
            for i,r in failures.items():
                used.append(r)
                priority[i]=-1
        if ok:
            used.append(ok)
            if method=='file':
                priority[ok['i']]=1
            else:
                for i in priority:
                    candidate=load(code[i],name,binding)
                    observations=[candidate(n)[1] for n in PROBES]
                    probes+=len(observations)
                    priority[i]+=2*(observations==ok['behavior'])
    return sorted(priority,key=priority.get,reverse=True),used,probes

def run_world(root,seed,method):
    memory=root/'attempts.jsonl'
    memory.touch()
    prior_failures=set()
    for step,(q,gold) in enumerate(world(seed)):
        start=time.perf_counter_ns()
        repo=root/q['repo']
        repo.mkdir(exist_ok=True)
        (repo/'dependency.lock').write_text(str(q['api']))
        api=int((repo/'dependency.lock').read_text())
        (repo/'dependency.py').write_text(APIS[api])
        binding={}
        exec((repo/'dependency.py').read_text(),binding)
        name='service_'+str(step)
        path=repo/(name+'.py')
        issue=f"Implement {name} for {label(q)} bias {q['bias']} api {api}"
        if q['switched']:
            issue+=' previous convention deprecated'
        code=[source(q['f'],i,name,q['bias'],api) for i in range(4)]
        before=memory.read_bytes()
        records=[json.loads(s) for s in before.splitlines()]
        rank_start=time.perf_counter_ns()
        order,used,probes=choose(method,q,records,code,name,binding)
        rank_ns=time.perf_counter_ns()-rank_start
        attempts=[]
        context=len(tok(issue))+sum(len(tok(json.dumps(r))) for r in used)
        generated=0
        for i in order[:2]:
            key=(q['f'],q['rev'],i)
            path.write_text(code[i])
            candidate=load(path.read_text(),name,binding)
            ok=all(candidate(n)==(q['bias'],expected(q['f'],gold,n)) for n in FIXTURES)
            attempts.append([i,int(ok),int(key in prior_failures)])
            generated+=len(tok(code[i]))+1
            if not ok:
                prior_failures.add(key)
                path.unlink()
            if method!='empty':
                record=dict(f=q['f'],repo=q['repo'],rev=q['rev'],i=i,ok=ok,step=step)
                if ok and method in ('exec','no_revision','no_failures'):
                    record['behavior']=[candidate(n)[1] for n in PROBES]
                    probes+=len(PROBES)
                with memory.open('a') as f:
                    f.write(json.dumps(record)+'\n')
            if ok:
                break
        delayed=None
        if q['switched'] and not q['module']:
            delayed=next((r for r in reversed(records) if r['f']==q['f'] and
                          r['rev']<q['rev'] and r['ok']),None)
            if delayed:
                with memory.open('a') as f:
                    f.write(json.dumps(delayed)+'\n')
        size=memory.stat().st_size
        yield dict(seed=seed,method=method,step=step,**q,gold=gold,attempts=attempts,
                   tokens=context+generated,context=context,generated=generated,
                   scan=len(before),stored=size,probes=probes,delayed=bool(delayed),
                   used=[r['step'] for r in used],rank_ns=rank_ns,ns=time.perf_counter_ns()-start)

def check():
    for f in FAMILIES:
        for api in [0,1]:
            b={}
            exec(APIS[api],b)
            for i in range(4):
                fun=load(source(f,i,'fn',1,api),'fn',b)
                for j in range(4):
                    for fixture in [FIXTURES,PROBES]:
                        assert (i==j)==all(fun(n)==(1,expected(f,j,n)) for n in fixture)
                try:
                    load(source(f,i,'fn',1,1-api),'fn',b)(2)
                except TypeError:
                    pass
                else:
                    raise AssertionError('Deprecated API unexpectedly accepted')

def run(out):
    check()
    out.mkdir(exist_ok=False)
    start=time.perf_counter()
    rng=random.Random(79017)
    with (out/'raw.jsonl').open('x') as fp:
        for seed in rng.sample(range(71000,71032),32):
            for method in rng.sample(METHODS,len(METHODS)):
                with tempfile.TemporaryDirectory() as base:
                    for row in run_world(Path(base),seed,method):
                        print(json.dumps(row,separators=(',',':')),file=fp)
            if time.perf_counter()-start>150:
                raise TimeoutError('wall limit')
    meta=dict(python=platform.python_version(),seconds=time.perf_counter()-start,
              source={x:hashlib.sha256((HERE/x).read_bytes()).hexdigest()
                      for x in ['study.py','PROTOCOL.md']},model=None,seed=79017)
    (out/'meta.json').write_text(json.dumps(meta,indent=2))

if __name__=='__main__':
    run(Path(sys.argv[1]))
