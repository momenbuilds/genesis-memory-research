import unittest
from itertools import product
from src.context.matrix import (
    step_matrix, compose, compose_recurrence, state_from_matrix,
    score_from_matrix, SegmentTree, matmul,
)
from src.memory.filter import transition, replay


def exact_score(log, votes, reset=32):
    p = [1] * len(votes)
    for row in log:
        p = transition([x * l for x, l in zip(p, row)], reset)
    yes = sum(a for a, b in zip(p, votes) if b)
    return 2 * yes - sum(p)


class TestMatrix(unittest.TestCase):
    def test_step_matrix_matches_transition(self):
        for K in (2, 3):
            for row in product((1, 2, 3), repeat=K):
                for r in (1, 2, 32):
                    for w in product((1, 2), repeat=K):
                        M = step_matrix(row, r)
                        got = [sum(M[i][j] * w[j] for j in range(K)) for i in range(K)]
                        want = transition([row[j] * w[j] for j in range(K)], r)
                        self.assertEqual(got, list(want), (row, r, w))

    def test_compose_score_matches_replay(self):
        for K, n in [(2, 2), (2, 3), (3, 2)]:
            for v, r in product(product((0, 1), repeat=K), (1, 2, 32)):
                for log in product(product((1, 2, 3), repeat=K), repeat=n):
                    M = compose(log, r)
                    self.assertEqual(score_from_matrix(M, v), exact_score(log, v, r),
                                     (log, v, r))
                    # warm state w = M 1 must equal the forward state
                    p = [1] * K
                    for row in log:
                        p = transition([x * l for x, l in zip(p, row)], r)
                    self.assertEqual(state_from_matrix(M), p)

    def test_composition_recurrence_matches_matmul(self):
        import random
        rng = random.Random(7)
        for K in (2, 3, 4):
            for t in range(0, 6):
                for _ in range(20):
                    log = [tuple(rng.randrange(1, 10) for _ in range(K))
                           for _ in range(t)]
                    for r in (1, 2, 32):
                        self.assertEqual(compose_recurrence(log, r), compose(log, r),
                                         (K, t, r, log))

    def test_segment_tree_product(self):
        # sub-range product must equal direct composition
        for K in (2, 3):
            log = [tuple((i * 7 + k) % 3 + 1 for k in range(K)) for i in range(8)]
            st = SegmentTree(log, 32)
            for lo in range(8):
                for hi in range(lo + 1, 9):
                    Mseg = st.product(lo, hi)
                    Mdir = compose(log[lo:hi], 32)
                    self.assertEqual(Mseg, Mdir, (lo, hi))

    def test_segment_tree_apply(self):
        # matrix-vector apply must equal forward replay for every sub-range
        for K in (2, 3):
            log = [tuple((i * 7 + k) % 3 + 1 for k in range(K)) for i in range(6)]
            st = SegmentTree(log, 32)
            for lo in range(6):
                for hi in range(lo + 1, 7):
                    p = [1] * K
                    for row in log[lo:hi]:
                        p = transition([x * l for x, l in zip(p, row)], 32)
                    self.assertEqual(st.apply(lo, hi, [1] * K), p, (K, lo, hi))

    def test_step_matrix_is_diag_plus_rank1(self):
        # M_i - a*diag(row) must be rank one (the outer product 1 row^T)
        for K in (2, 3, 4):
            row = tuple((i * 7) % 9 + 1 for i in range(K))
            a = K * (32 - 1)
            M = step_matrix(row, 32)
            resid = [[M[i][j] - (a * row[i] if i == j else 0) for j in range(K)]
                     for i in range(K)]
            # every column j of resid equals row[j] (constant across rows)
            for j in range(K):
                self.assertEqual([resid[i][j] for i in range(K)], [row[j]] * K)


if __name__ == '__main__':
    unittest.main()
