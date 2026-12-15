"""Exact edit-robustness certificate for the fixed-share filter.

The unnormalized decision score s = d^T M_t ... M_1 1 is multi-linear in the
emissions e_1..e_t (each scalar e_{i,k} appears exactly once, inside D_i).
Holding every other emission fixed, s is therefore an *exact* linear function
of any single emission e_j:

    s(e_j) = sum_k I_{j,k} * e_{j,k},   I_{j,k} = c_{j,k} * a_{j-1,k}

where a_{j-1} is the forward unnormalized state before event j and c_j is the
backward co-vector just before applying D_j. No Taylor expansion is involved:
the linear map is exact. This gives a closed-form, O(K) certificate that an
edit to a single event (changing its likelihoods within a box) cannot reverse
the decision.

Multiple uncertain events are multi-affine, so the exact range needs a vertex
scan in general; a valid *sufficient* (not necessary) certificate follows from
the triangle inequality over the exact per-variable derivatives.
"""
from src.memory.filter import transition


def forward_states(log, reset=32):
    """Unnormalized forward states a_i = T D_i ... T D_1 * 1, plus a_0 = 1."""
    a = [1] * len(log[0]) if log else [1]
    states = [a]
    for row in log:
        a = transition([x * l for x, l in zip(a, row)], reset)
        states.append(a)
    return states


def influences(log, votes, reset=32):
    """Exact per-event influence vectors I_j = c_j * a_{j-1} (componentwise).

    Returns a list parallel to `log` of K-tuples. The final unnormalized score
    equals sum_k I_j[k] * log[j][k] for every j simultaneously.
    """
    size = len(log)
    if size == 0:
        return []
    states = forward_states(log, reset)
    d = [2 * b - 1 for b in votes]
    co = [None] * size
    for j in range(size - 1, -1, -1):
        d = transition(d, reset)          # c_j, the co-vector before D_j
        co[j] = d
        d = [v * l for v, l in zip(d, log[j])]   # apply D_j
    return [tuple(c * a for c, a in zip(co[j], states[j])) for j in range(size)]


def single_edit_range(log, votes, j, reset=32, low=1, high=9):
    """Exact [min_s, max_s] of the decision score as event j ranges in [low, high]^K."""
    I = influences(log, votes, reset)[j]
    lo = sum(i * (low if i >= 0 else high) for i in I)
    hi = sum(i * (high if i >= 0 else low) for i in I)
    return lo, hi


def edit_robust(log, votes, j, reset=32, low=1, high=9):
    """True iff no value of event j within [low, high]^K reverses the decision."""
    lo, hi = single_edit_range(log, votes, j, reset, low, high)
    return (lo >= 0) or (hi < 0)


def multi_edit_bound(log, votes, edits, reset=32, low=1, high=9):
    """Sufficient robustness certificate for several uncertain events.

    `edits` maps event index to a (low, high) box (defaults to [1,9]^K).
    Bounds the worst-case simultaneous score change by the triangle inequality
    over exact per-variable derivatives. Returns (certified, margin) where
    `certified` is True only when the decision is provably invariant.
    """
    size = len(log)
    I = influences(log, votes, reset)
    states = forward_states(log, reset)
    p = states[-1]
    score = sum(a for a, b in zip(p, votes) if b) * 2 - sum(p)  # 2*yes - total
    slack = 0
    for j, (lo, hi) in edits.items():
        for k, i in enumerate(I[j]):
            slack += abs(i) * (hi - lo)
    return (score - slack >= 0) or (score + slack < 0), (score, slack)
