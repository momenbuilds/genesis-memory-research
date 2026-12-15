from phase6.common import run,p,full
from phase6.baselines import clean,index,render
from phase6.v4 import select
def systems(d):
    scores,sr,tr,turns=index(clean(d))
    yield 'h10',*full(d,sr[:10])
    for a in ['v4','unary']:
        yield a,*render(turns,select(sr,tr,turns,a=='v4'))
    yield 'turn20',*render(turns,tr[:20])
    local=[i for i in tr if turns[i][0] in sr[:10]]
    yield 'hier20',*render(turns,local[:20])
    yield 'aggregate',*render(turns,[i for i in local if turns[i][3]=='user']+local[:10])
    k=max(range(1,min(len(sr),20)),key=lambda i:scores[sr[i-1]]-scores[sr[i]])
    yield 'adaptive',*full(d,sr[:k])
    for n in [5,20]:yield 'h'+str(n),*full(d,sr[:n])
if __name__=='__main__':run('test',systems,8)
