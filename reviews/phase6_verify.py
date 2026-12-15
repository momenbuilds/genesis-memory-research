"""Run with python3 -B -m reviews.phase6_verify > /tmp/recheck.json."""
import itertools as it
import json
import random
from collections import Counter
from pathlib import Path
from benchmarks.generators.stream import stream
from src.memory.filter import emit,transition
from src.context.matrix import SegmentTree, step_matrix, matvec
from src.context.influence import single_edit_range
from src.context.robust import vertex_range, influence_bound, naive_triangle
from src.context.affine import affine_range

def bounds(log,v,edits):
    lo=hi=[2*x-1 for x in v]
    for j in reversed(range(len(log))):
        lo,hi=transition(lo,32),transition(hi,32)
        box=[edits[j]]*len(v) if j in edits else [(x,x) for x in log[j]]
        lo=[min(a*x,b*x) for x,(a,b) in zip(lo,box)]
        hi=[max(a*x,b*x) for x,(a,b) in zip(hi,box)]
    return minmax(lo,hi)

def minmax(lo,hi):
    return [sum(lo),sum(hi)]

def run():
    n=0
    for t in [2,3]:
        for log in it.product(list(it.product([1,9],repeat=2)),repeat=t):
            st=SegmentTree(log)
            for j in range(t):
                a=st.apply(0,j,[1,1])
                got=st.apply(j+1,t,matvec(step_matrix((2,3),32),a))
                x=[1,1]
                for row in log[:j]+((2,3),)+log[j+1:]:
                    x=transition([u*w for u,w in zip(row,x)],32)
                assert got==x
            for v in it.product([0,1],repeat=2):
                for mask in range(1,2**t):
                    edits={j:(1,9) for j in range(t) if mask>>j&1}
                    got=bounds(log,v,edits)
                    assert got==list(vertex_range(log,v,edits))
                    if len(edits)==1:
                        assert got==list(single_edit_range(log,v,next(iter(edits))))
                    n+=1
    # Asymmetric maps require the transpose. (1 2 / 3 1) times (4,5).
    assert matvec([[1,2],[3,1]],[4,5])==[14,17]
    assert 14-17==4*(1-3)+5*(2-1)
    rng=random.Random(12345)
    rows=list(map(json.loads,Path('results/raw/editcert.jsonl').read_text().splitlines()))
    counts=Counter()
    out=[]
    for r in rows:
        items=list(stream(r['seed'],r['mode'],32,4,.17,37))
        log=[emit(x,obs) for x,y,obs in items]
        v=items[-1][0]
        ed={j:(1,9) for j in rng.sample(range(len(log)),r['m'])}
        lo,hi=bounds(log,v,ed)
        assert bounds(log,v,{})==[r['s0']]*2
        if r['exact'] is not None:
            assert [lo,hi]==r['exact']
        assert list(influence_bound(log,v,ed))==[r['s0'],r['influence'][1]-r['s0']]
        key=r['mode']+str(r['m'])
        counts[key]+=int(lo>=0 or hi<0)
        out.append([r['mode'],r['seed'],list(ed),lo,hi])
    assert len(rows)==360
    log=[(1,1)]*2
    ed={0:(1,9),1:(1,2)}
    v=(1,1)
    x,b=influence_bound(log,v,ed)
    assert x+b<bounds(log,v,ed)[1]
    full={0:(1,9),1:(1,9)}
    y,d=naive_triangle(log,v,full)
    assert y+d<bounds(log,v,full)[1]
    a=affine_range([(9,9)]*17,v,{0:(1,9)})
    exact=bounds([(9,9)]*17,v,{0:(1,9)})
    assert a[0]>exact[0] or a[1]<exact[1]
    return dict(exhaustive=n,counts=dict(sorted(counts.items())),
        unequal_box=[x+b,bounds(log,v,ed)[1]],naive=[y+d,bounds(log,v,full)[1]],
        rounded=a,exact=exact,rows=out)

if __name__=='__main__':
    print(json.dumps(run(),separators=(',',':')))
