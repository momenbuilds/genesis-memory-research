from src.context.certificate import decide
from src.context.bounded import bounded
from src.memory.filter import replay,transition,update

rows=[(1,9),(9,1)]
x=(1,0)
d=[1,-1]
for row in reversed(rows):
    d=transition(d,32)
    print('projected',d)
    d=[a*b for a,b in zip(d,row)]
print('score',sum(d),'forward',replay(rows,x))
assert sum(d)==4960
assert decide(rows,x)==(1,2)
assert bounded(rows,x,9)==(1,1)
assert decide([(1,1)]*256,x)==(1,256)
print('one positive observation', update([1,1],(9,1),32))
