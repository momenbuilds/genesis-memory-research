"""Worst-case continuation over independent intervals of likelihoods."""
from src.memory.filter import transition


def envelope(d, n, reset, cap, depth=None):
    # d is after applying the transition, before reading the next emission.
    low,high=d,d
    for j in range(n):
        low=[min(v,v*cap) for v in low]
        high=[max(v,v*cap) for v in high]
        if j+1 == n:
            return sum(low),sum(high)
        low,high=transition(low,reset),transition(high,reset)
        if min(low)>=0 or max(high)<0 or (depth is not None and j+1>=depth):
            return min(low),max(high)
    raise ValueError('requires unread evidence')


def bounded(log,votes,cap,reset=32,depth=None):
    d=[2*v-1 for v in votes]
    for n in range(len(log),0,-1):
        d=transition(d,reset)
        if min(d)>=0:
            return 1,len(log)-n
        if max(d)<0:
            return 0,len(log)-n
        lo,hi=envelope(d,n,reset,cap,depth)
        if lo>=0 or hi<0:
            return int(lo>=0),len(log)-n
        d=[x*l for x,l in zip(d,log[n-1])]
    return int(sum(d)>=0),len(log)
