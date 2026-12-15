from phase6.baselines import clean,index,render,controls,run
from phase6.v4 import select
import sys
def candidates(d):
    _,sr,tr,turns=index(clean(d))
    for a in ['v4','unary']:
        yield a,*render(turns,select(sr,tr,turns,a=='v4'))
def allarms(d):
    yield from controls(d)
    yield from candidates(d)
if __name__=='__main__':
    tag=sys.argv[1]
    run(tag,allarms if tag=='test' else candidates,6)
