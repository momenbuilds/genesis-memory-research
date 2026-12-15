import itertools,json,platform,random,subprocess
from src.context.certificate import decide
from src.memory.filter import emit, predict, replay, update
from benchmarks.generators.stream import stream
from experiments.scripts.cost import timed


def size(obj):
    return len(json.dumps(obj,separators=(',',':')).encode())


def subsets(log,x,y):
    seq=log[-6:]
    u={}
    for mask in range(64):
        rows=[l if mask & (1<<i) else (1,)*8 for i,l in enumerate(seq)]
        u[mask]=int(replay(rows,x)[0]==y)
    bad=total=loss=tests=0
    for s in u:
        absent=[1<<i for i in range(6) if not s & (1<<i)]
        for i in absent:
            tests+=1
            loss+=int(u[s|i]<u[s])
        for i,j in itertools.combinations(absent,2):
            total+=1
            bad+=int(u[s|i]+u[s|j]<u[s]+u[s|i|j])
    return dict(violations=bad,squares=total,harmful=loss,edges=tests,
                latest=u[48],oracle=max(u[s] for s in u if s.bit_count()==2),
                empty=u[0],full=u[63])


def build(log):
    states=[[1]*8]
    for e in log:
        states.append(update(states[-1],e,32))
    return states


def run(seed):
    rows=list(stream(seed,'drift',272))
    log=[emit(x,y) for x,_,y in rows[:256]]
    states,elapsed=timed(lambda:build(log))
    queries=[r[0] for r in rows[256:]]
    rng=random.Random(seed)
    result=dict(seed=seed,build_ns=elapsed,log_bytes=size(log),warm_bytes=size(states[-1]),
                cache_bytes={i:size(states[i::i]) for i in (1,16,64)},
                subsets=subsets(log,queries[0],rows[256][1]),cases=[])
    for age in (1,16,128,256):
        changed=log.copy()
        changed[-age]=tuple(10-v for v in log[-age])
        def fresh(start,qs):
            p=states[start]
            for j in range(start,256):
                p=update(p,changed[j],32)
            return [predict(p,x)[0] for x in qs],256-start

        def lazy(qs,threshold):
            actions=[]
            reads=0
            for idx,x in enumerate(qs):
                if reads>=threshold:
                    tail,cost=fresh(0,qs[idx:])
                    return actions+tail,reads+cost
                a,l=decide(changed,x)
                actions.append(a)
                reads+=l
            return actions,reads

        for count in (1,16):
            qs=queries[:count]
            methods=dict(full=lambda:fresh(0,qs),stale=lambda:fresh(256,qs),
                         suffix=lambda:lazy(qs,10**9),lazy=lambda:lazy(qs,256))
            for k in (1,16,64):
                methods['cp'+str(k)]=lambda k=k:fresh((256-age)//k*k,qs)
            ref=fresh(0,qs)[0]
            for m in rng.sample(list(methods),len(methods)):
                (acts,reads),ns=timed(methods[m])
                err=sum(a!=b for a,b in zip(acts,ref))
                assert len(acts)==count and (m=='stale' or not err)
                result['cases'].append(dict(age=age,queries=count,method=m,ns=ns,reads=reads,errors=err))
    return result


if __name__=='__main__':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    with open('results/raw/edits.jsonl','x') as f:
        for seed in range(12000,12064):
            print(json.dumps(dict(commit=commit,python=platform.python_version(),**run(seed))),file=f)
