"""A snapshot shortcut. The selected rule is a guess until certification."""
from src.memory.filter import update, transition
from src.context.certificate import decide


class Cached:
    def __init__(self,log):
        self.log=log
        self.rows={}
        self.calls=0

    def __len__(self):
        return len(self.log)

    def __getitem__(self,i):
        self.calls+=1
        if i not in self.rows:
            self.rows[i]=self.log[i]
        return self.rows[i]


def dominant(log,k,width=16,reset=32):
    start=max(0,len(log)-width)
    p=[1]*k
    for i in range(start,len(log)):
        p=update(p,log[i],reset)
    j=max(range(k),key=p.__getitem__)
    d=[1 if h==j else -1 for h in range(k)]
    for i in range(len(log)-1,start-1,-1):
        d=transition(d,reset)
        if min(d)>0:
            return j
        d=[v*l for v,l in zip(d,log[i])]
    if start==0 and sum(d)>0:
        return j
    return None


def batch(log,queries,method):
    store=Cached(log)
    answers=[]
    known={}
    j=dominant(store,len(queries[0])) if method=='majority' else None
    for x in queries:
        if j is not None:
            answers.append(x[j])
        else:
            if method=='individual' or x not in known:
                known[x]=decide(store,x)[0]
            answers.append(known[x])
    return answers,len(store.rows),store.calls,j
