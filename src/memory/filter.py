"""Binary decisions. Integers allow exact comparisons even at ties."""
from math import gcd
from functools import reduce


def emit(votes, y, odds=9):
    return tuple(odds if v == y else 1 for v in votes)


def transition(v, reset):
    # Uniform reset with probability 1/reset. Skip common denominator K*reset.
    a, s = len(v) * (reset - 1), sum(v)
    return [a*x + s for x in v]


def normalize(v):
    d = reduce(gcd, v)
    return [x//d for x in v] if d > 1 else v


def update(p, likelihood, reset):
    return normalize(transition([x*l for x, l in zip(p, likelihood)], reset))


def replay(log, votes, reset=32):
    p = [1]*len(votes)
    for e in log:
        p = update(p, e, reset)
    return predict(p, votes)


def predict(p, votes):
    yes = sum(x for x, v in zip(p, votes) if v)
    return int(2*yes >= sum(p)), yes/sum(p)


def suffix(log, votes, reset=32):
    """Return action and number of past emissions touched. Tie chooses 1."""
    d = [2*x-1 for x in votes]
    n = 0
    for e in reversed(log):
        if min(d) >= 0:
            return 1, n
        if max(d) < 0:
            return 0, n
        d = [x*l for x, l in zip(transition(d, reset), e)]
        n += 1
    return int(sum(d) >= 0), n
