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


def rectangular_extrema(log, votes, lo, hi, reset=32):
    """Exact min/max score over independent per-entry intervals [lo,hi].

    This is the multi-edit rectangular bound of mathematics/phase6_audit.tex.
    It is exact for independent entries and fixed-share transitions; coupled
    entries (for example the paired alphabet) can make it only a bound.
    """
    K = len(votes)
    if len(lo) != len(log) or len(hi) != len(log):
        raise ValueError("log, lo and hi must have the same length")
    L = [2 * v - 1 for v in votes]
    U = L[:]
    for i in range(len(log) - 1, -1, -1):
        a = transition(L, reset)
        b = transition(U, reset)
        L = [min(lo[i][k] * a[k], hi[i][k] * a[k]) for k in range(K)]
        U = [max(lo[i][k] * b[k], hi[i][k] * b[k]) for k in range(K)]
    return sum(L), sum(U)
