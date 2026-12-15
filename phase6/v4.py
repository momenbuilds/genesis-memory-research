"""No annotation inputs. Exact maximum of a specified local proxy."""
def solve(ids,groups,weights,budget,links=True):
    # State = count, suffix run length capped at two. Linked factors end here.
    dp={(0,0):(0,())}
    for j,i in enumerate(ids):
        nxt={}
        for (n,r),(score,path) in dp.items():
            if j==0 or groups[j]!=groups[j-1]:r=0
            for take in (0,1):
                if n+take>budget:continue
                key=n+take,min(2,r+1) if take else 0
                gain=weights[j]
                if links and r:gain+=.48*max(weights[j],weights[j-1])
                if links and r==2:gain+=.30*max(weights[j],weights[j-2])
                value=(score+take*gain,path+(i,) if take else path)
                if key not in nxt or value>nxt[key]:nxt[key]=value
        dp=nxt
    return max(dp.values())

def select(sr,tr,turns,links=True):
    ids=[i for i,t in enumerate(turns) if t[0] in sr[:10]]
    ranks={i:r for r,i in enumerate(tr)}
    groups=[turns[i][0] for i in ids]
    w=[(1 if turns[i][3]=='user' else .64)*(1/(8+ranks[i])+.25/(5+sr.index(turns[i][0]))) for i in ids]
    return solve(ids,groups,w,20,links)[1]
