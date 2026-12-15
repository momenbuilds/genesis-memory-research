import unittest
from itertools import product
from src.context.matrix import (
    step_matrix, compose, state_from_matrix, score_from_matrix, SegmentTree,
    matmul,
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


if __name__ == '__main__':
    unittest.main()
