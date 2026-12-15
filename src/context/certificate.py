"""Decision-only replay with explicit random-access accounting."""
from src.memory.filter import transition


def decide(log, votes, reset=32):
    d = [2*b-1 for b in votes]
    size = len(log)
    for used in range(size):
        # The next unread positive diagonal cannot affect component signs.
        d = transition(d, reset)
        if min(d) >= 0:
            return 1, used
        if max(d) < 0:
            return 0, used
        row = log[size-used-1]
        d = [v*l for v,l in zip(d,row)]
    return int(sum(d) >= 0), size
