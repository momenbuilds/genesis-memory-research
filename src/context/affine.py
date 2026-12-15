"""Affine arithmetic for sound range computation of the filter's decision score.

Each quantity is represented as c + sum_s v_s * eps_s + err, where the eps_s are
independent unit symbols in [-1,1] and err is a nonnegative remainder that
absorbs every dropped quadratic/correlation term. Multiplying by an uncertain
factor (mid + rad*eps) introduces products of existing symbols with the new one;
these are rounded conservatively into err. The result is a sound (never
under-approximating) interval for the score of any multi-affine expression built
from the filter's recurrence.
"""


class _Aff:
    __slots__ = ('c', 'v', 'e')

    def __init__(self, c, v=None, e=0):
        self.c = c
        self.v = {} if v is None else v
        self.e = e


def affine_range(log, votes, edits, reset=32):
    """Sound [min,max] for the decision score under the edit box.

    O(t * K^2 * m) in the worst case (m = number of uncertain coordinates).
    """
    K = len(log[0])
    sym = 0
    state = [_Aff(1) for _ in range(K)]
    for j, row in enumerate(log):
        if j in edits:
            lo, hi = edits[j]
            mid = (lo + hi) / 2
            rad = (hi - lo) / 2
            new_state = []
            for k in range(K):
                a = state[k]
                nc = mid * a.c
                nv = {s: mid * v for s, v in a.v.items()}
                nv[sym] = rad * a.c
                ne = mid * a.e + rad * (sum(abs(v) for v in a.v.values()) + a.e)
                new_state.append(_Aff(nc, nv, ne))
                sym += 1
            state = new_state
        else:
            state = [_Aff(a.c * l, {s: v * l for s, v in a.v.items()}, a.e * l)
                     for a, l in zip(state, row)]
        # apply transition T = K(r-1) I + 11^T  (linear)
        tot_c = sum(a.c for a in state)
        tot_e = sum(a.e for a in state)
        syms = set()
        for a in state:
            syms.update(a.v)
        out = []
        for a in state:
            nv = {s: K * (reset - 1) * a.v.get(s, 0) + sum(b.v.get(s, 0) for b in state)
                  for s in syms}
            out.append(_Aff(K * (reset - 1) * a.c + tot_c, nv,
                            K * (reset - 1) * a.e + tot_e))
        state = out
    d = [2 * b - 1 for b in votes]
    center = sum(dk * a.c for dk, a in zip(d, state))
    spread = sum(abs(dk) * (sum(abs(v) for v in a.v.values()) + a.e)
                 for dk, a in zip(d, state))
    return center - spread, center + spread
