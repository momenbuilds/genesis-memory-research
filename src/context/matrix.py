"""Reassessment of the incremental-update result via the filter's structure.

Each step is M_i = T D_i = a D_i + 1 d_i^T  with a = K(r-1), d_i = diag(D_i).
That is "diagonal plus rank-one". The rank-one structure makes products cheap:

  * a matrix product by one step is O(K^2) (not O(K^3)), via the rank-one
    form  M_i M = a D_i M + 1 (d_i M), where d_i is the row diag(D_i);

  * the full composition M_t...M_1 is a single KxK matrix that is a sufficient
    statistic for every query on this snapshot (any contrast d: s = d^T M 1);

  * a segment tree over KxK sub-range products gives O(K^2 log t) state
    reconstruction after a single edit, versus O(Kt) full replay.

This refines the earlier claim "no sublinear incremental update": true for the
O(K) warm point-state, but a richer O(K^2) matrix state does support sublinear
(edit-time) reconstruction. The trade is storage: O(K^2) per node vs O(K).

All operation counts in this module are unit-cost arithmetic operations on
exact integers, not bit operations. Entries grow by a factor O(Kr) per step and
are sums of products of the emissions, so at depth t their bit length is
O(log K + t(log(Kr) + log E)), where E bounds the emission magnitudes. Exact
integer work and storage are larger than the operation counts, and larger
emissions increase them even when the operation counts do not change.
"""
from src.memory.filter import transition


def step_matrix(row, reset):
    """KxK matrix of M_i = T D_i = a D_i + 1 d_i^T  (d_i = diag(D_i) = row)."""
    K = len(row)
    a = K * (reset - 1)
    return [[(a * row[i] if i == j else 0) + row[j] for j in range(K)]
            for i in range(K)]


def compose(log, reset=32):
    """M = M_t ... M_1 as a KxK matrix (list of lists)."""
    if not log:
        K = 1
        return [[1]]
    K = len(log[0])
    M = [[1 if i == j else 0 for j in range(K)] for i in range(K)]
    for row in log:
        M = matmul(step_matrix(row, reset), M)
    return M


def compose_recurrence(log, reset=32):
    """M = M_t ... M_1 via the correct O(K^2)-per-step recurrence.

    M_i P = a D_i P + 1 (d_i P), with d_i the row diag(D_i).  This is the
    recurrence documented in `docs/proofs/VERIFIED_PROOFS.tex`; it is tested against
    the generic dense product.
    """
    if not log:
        return [[1]]
    K = len(log[0])
    a = K * (reset - 1)
    M = [[1 if i == j else 0 for j in range(K)] for i in range(K)]
    for row in log:
        rM = [sum(row[k] * M[k][j] for k in range(K)) for j in range(K)]
        M = [[a * row[i] * M[i][j] + rM[j] for j in range(K)]
             for i in range(K)]
    return M


def matmul(A, B):
    K = len(A)
    return [[sum(A[i][p] * B[p][j] for p in range(K)) for j in range(K)]
            for i in range(K)]


def matvec(A, v):
    K = len(A)
    return [sum(A[i][j] * v[j] for j in range(K)) for i in range(K)]


def state_from_matrix(M):
    """w = M 1 (column sums)."""
    return [sum(row) for row in M]


def score_from_matrix(M, votes):
    """d^T M 1 = d^T w."""
    w = state_from_matrix(M)
    return sum(d * wi for d, wi in zip([2 * b - 1 for b in votes], w))


class SegmentTree:
    """Segment tree of KxK sub-range products. Query O(K^2 log t)."""

    def __init__(self, log, reset=32):
        self.K = len(log[0]) if log else 1
        self.reset = reset
        self.n = len(log)
        size = 1
        while size < self.n:
            size *= 2
        self.size = size
        self.tree = [None] * (2 * size)
        for i in range(self.n):
            self.tree[size + i] = step_matrix(log[i], reset)
        for i in range(size - 1, 0, -1):
            if self.tree[2 * i] is None:
                self.tree[i] = self.tree[2 * i + 1]
            elif self.tree[2 * i + 1] is None:
                self.tree[i] = self.tree[2 * i]
            else:
                self.tree[i] = matmul(self.tree[2 * i + 1], self.tree[2 * i])

    def product(self, lo, hi):
        """M_{hi-1} ... M_{lo} over [lo, hi)."""
        lo += self.size
        hi += self.size
        left = right = None
        while lo < hi:
            if lo & 1:
                left = self.tree[lo] if left is None else matmul(self.tree[lo], left)
                lo += 1
            if hi & 1:
                hi -= 1
                right = matmul(right, self.tree[hi]) if right is not None else self.tree[hi]
            lo >>= 1
            hi >>= 1
        if left is None:
            return right
        if right is None:
            return left
        return matmul(right, left)

    def apply(self, lo, hi, vec):
        """Apply the product M_{hi-1}...M_{lo} to a vector (O(K^2 log t))."""
        left_segs, right_segs = [], []
        l, h = lo + self.size, hi + self.size
        while l < h:
            if l & 1:
                left_segs.append(self.tree[l])
                l += 1
            if h & 1:
                h -= 1
                right_segs.append(self.tree[h])
            l >>= 1
            h >>= 1
        v = list(vec)
        for M in left_segs + right_segs[::-1]:
            v = matvec(M, v)
        return v
