"""Exact extrema for an additive query over a bipartite identity constraint."""
def optimum(rows, group, sign=1):
    n=len(rows)
    # Minimize signed sum via Hungarian shortest augmenting paths.
    costs=[[min(sign*v for v in vals) if j in group else 0 for j in range(n)] for ids,vals in rows]
    u,v,p,prev=([0]*(n+1) for _ in range(4))
    for i in range(1,n+1):
        p[0]=i
        j=0
        used=set()
        slack=[float('inf')]*(n+1)
        while p[j]:
            used.add(j)
            a=p[j]
            for b in rows[a-1][0]:
                k=b+1
                if k in used:continue
                diff=costs[a-1][b]-u[a]-v[k]
                if diff<slack[k]:
                    slack[k],prev[k]=diff,j
            delta,k=min((slack[h],h) for h in range(1,n+1) if h not in used)
            if delta==float('inf'):raise ValueError('infeasible')
            for h in range(n+1):
                if h in used:u[p[h]]+=delta;v[h]-=delta
                else:slack[h]-=delta
            j=k
        while j:
            k=prev[j]
            p[j]=p[k]
            j=k
    witness=[0]*n
    for j in range(1,n+1):witness[p[j]-1]=j-1
    assert all(u[i+1]+v[j+1]<=costs[i][j] for i,(ids,_) in enumerate(rows) for j in ids)
    val=sum(costs[i][j] for i,j in enumerate(witness))
    assert sum(u[1:])+sum(v[1:])==val
    return sign*val,dict(match=witness,left=u[1:],right=v[1:])

def bounds(rows,group,distinct=True,closed=True):
    if not closed:return None
    n=len(rows)
    if any(not ids or not vals or not set(ids)<=set(range(n)) or any(type(x)!=int for x in vals) for ids,vals in rows):
        raise ValueError('invalid domains')
    if distinct:
        return tuple(optimum(rows,group,s)[0] for s in (1,-1))
    vals=[[x if j in group else 0 for j in ids for x in vs] for ids,vs in rows]
    return sum(map(min,vals)),sum(map(max,vals))
def answer(b,t):
    if b is None:return None
    return True if b[0]>=t else False if b[1]<t else None
