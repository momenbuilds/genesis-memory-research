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


def _matvec(A, v):
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


def _matTvec(A, v):
    return [sum(A[i][j] * v[i] for i in range(len(A))) for j in range(len(v))]


def positive_columns(T):
    """True when every column of a nonnegative matrix has a positive entry.

    This is the structural condition that keeps a nonzero prefix state nonzero
    (Proposition 1 of VERIFIED_PROOFS.tex).  It is sufficient, not necessary.
    """
    K = len(T)
    return all(any(T[i][j] > 0 for i in range(K)) for j in range(K))


def forward_transitions(log, votes, transitions, initial=None):
    """Exact forward replay for arbitrary nonnegative transitions."""
    K = len(votes)
    p = list(initial) if initial is not None else [1] * K
    for row, T in zip(log, transitions):
        p = _matvec(T, [p[j] * row[j] for j in range(K)])
    s = sum((2 * v - 1) * p[j] for j, v in enumerate(votes))
    return int(s >= 0)


def backward_transitions(log, votes, transitions, initial=None):
    """Unchecked backward scan; used to exhibit the zero-state failure.

    The exhaustion test is b^T p_0, not sum(b): a nonuniform initial state
    changes the score.  Early sign exits remain independent of p_0 when p_0 is
    nonnegative.
    """
    init = [1] * len(votes) if initial is None else list(initial)
    if any(x < 0 for x in init):
        raise ValueError("initial state must be nonnegative")
    b = [2 * v - 1 for v in votes]
    used = 0
    for i in range(len(log) - 1, -1, -1):
        b = _matTvec(transitions[i], b)
        if min(b) >= 0:
            return 1, used
        if max(b) < 0:
            return 0, used
        b = [b[j] * log[i][j] for j in range(len(b))]
        used += 1
    return int(sum(b[j] * init[j] for j in range(len(b))) >= 0), used


def decide_transitions(log, votes, transitions, initial=None, safe=True):
    """Backward certificate for explicit T_i, with an exact fallback.

    With ``safe=True`` (default), the backward scan is used only when every
    transition has no zero column; otherwise the exact forward replay is used.
    This makes the result sound for arbitrary nonnegative transitions, at the
    cost of a full pass in the zero-state case.
    """
    if len(log) != len(transitions):
        raise ValueError("log and transitions must have the same length")
    if safe:
        init = [1] * len(votes) if initial is None else list(initial)
        if any(x < 0 for x in init):
            raise ValueError("initial state must be nonnegative")
        if not any(x > 0 for x in init):
            return forward_transitions(log, votes, transitions, initial), len(log)
        if not all(positive_columns(T) for T in transitions):
            return forward_transitions(log, votes, transitions, initial), len(log)
    return backward_transitions(log, votes, transitions, initial)
