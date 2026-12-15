"""Scalable multi-edit decision certificates for the fixed-share filter.

Four methods for deciding whether a set of edited events (each coordinate of
each edited emission ranging independently in [lo,hi]) can reverse the reader's
binary decision, with a spectrum of cost vs tightness. All "sound" methods are
conservative: if they certify, no admissible edit flips the decision.

  vertex_range    exact (enumerates box vertices; multi-affine => extrema at
                  vertices). Sound and exact, exponential in m*K.
  interval_range  naive interval arithmetic on the forward recurrence.
                  Sound, O(tK), loose (ignores correlation).
  influence_bound telescoping monotone-influence bound. Sound, O(m t K),
                  tight for sparse edits. See PHASE_2_HANDOFF.md for the proof.
  naive_triangle  the previously-proposed per-coordinate triangle bound,
                  retained only to document that it is UNSOUND (cross terms).
"""
from src.memory.filter import transition
from src.context.influence import influences


def _score(log, votes, reset=32):
    p = [1] * len(votes)
    for row in log:
        p = transition([x * l for x, l in zip(p, row)], reset)
    yes = sum(a for a, b in zip(p, votes) if b)
    return 2 * yes - sum(p)


def vertex_range(log, votes, edits, reset=32, cap=1 << 16):
    """Exact [min_score, max_score] over the edit box. None if too large."""
    from itertools import product
    slots = [(j, k) for j in edits for k in range(len(log[j]))]
    if (1 << len(slots)) > cap:
        return None
    scores = set()
    for assignment in product((0, 1), repeat=len(slots)):
        mutated = [list(row) for row in log]
        for (j, k), bit in zip(slots, assignment):
            lo, hi = edits[j]
            mutated[j][k] = hi if bit else lo
        scores.add(_score(mutated, votes, reset))
    return min(scores), max(scores)


def interval_range(log, votes, edits, reset=32):
    """Naive forward interval arithmetic. Sound, O(tK)."""
    K = len(log[0])
    lo_v = [1] * K
    hi_v = [1] * K
    for j, row in enumerate(log):
        if j in edits:
            lo, hi = edits[j]
            lo_v = [x * lo for x in lo_v]
            hi_v = [x * hi for x in hi_v]
        else:
            lo_v = [x * l for x, l in zip(lo_v, row)]
            hi_v = [x * l for x, l in zip(hi_v, row)]
        lo_v = transition(lo_v, reset)
        hi_v = transition(hi_v, reset)
    yes_lo = sum(a for a, b in zip(lo_v, votes) if b)
    yes_hi = sum(a for a, b in zip(hi_v, votes) if b)
    tot_lo = sum(lo_v)
    tot_hi = sum(hi_v)
    return 2 * yes_lo - tot_hi, 2 * yes_hi - tot_lo


def influence_bound(log, votes, edits, reset=32):
    """Telescoping monotone-influence bound on |score - score0|.

    Sound and (for sparse edits) tight. Returns (score0, B) such that every
    admissible edit keeps the score in [score0 - B, score0 + B].

    Proof sketch (full version in PHASE_2_HANDOFF.md):
      score is multi-affine, so for any path changing edits one at a time,
        score(e)-score(e0) = sum_j sum_k I_{j,k}^{path} (e_{j,k}-e0_{j,k})
      where I_{j,k} = c_{j,k} * a_{j-1,k}, c_j depends only on later events
      (fixed at e0 in the path) and a_{j-1} only on earlier events. Every
      coordinate of the forward state a is monotone nondecreasing in each
      emission (nonnegative transition and diagonals), so |I_{j,k}| <=
      |c_{j,k}| * a_{j-1,k}^{(hi)} with earlier uncertain events raised to hi.
    """
    K = len(log[0])
    size = len(log)
    # Raw backward co-vectors c_j (NOT the influence products c_j * a_{j-1}).
    d = [2 * b - 1 for b in votes]
    co = [None] * size
    for j in range(size - 1, -1, -1):
        d = transition(d, reset)
        co[j] = d
        d = [v * l for v, l in zip(d, log[j])]
    score0 = _score(log, votes, reset)
    B = 0
    edits_set = set(edits)
    for j in sorted(edits):
        lo, hi = edits[j]
        a = [1] * K
        for i in range(j):
            row = (hi,) * K if i in edits_set else log[i]
            a = transition([x * l for x, l in zip(a, row)], reset)
        B += (hi - lo) * sum(abs(co[j][k]) * a[k] for k in range(K))
    return score0, B


def naive_triangle(log, votes, edits, reset=32):
    """UNSOUND. Kept only to document the failure (cross terms are dropped).

    Uses influence vectors evaluated entirely at the original point, which
    under-estimates the worst case when several edits interact multi-affinely.
    """
    I = influences(log, votes, reset)
    score0 = _score(log, votes, reset)
    slack = 0
    for j, (lo, hi) in edits.items():
        slack += (hi - lo) * sum(abs(i) for i in I[j])
    return score0, slack


def robust_from_range(rng):
    """Given a [min,max] score range, is the decision invariant?"""
    if rng is None:
        return None
    lo, hi = rng
    return (lo >= 0) or (hi < 0)
