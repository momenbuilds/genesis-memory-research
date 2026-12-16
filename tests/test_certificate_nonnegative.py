import itertools
import random
import unittest
from src.context.certificate import (
    backward_transitions,
    decide,
    decide_transitions,
    forward_transitions,
    positive_columns,
)
from src.context.matrix import step_matrix
from src.memory.filter import replay


def fixed_share_transitions(K, reset, t):
    T = step_matrix([1] * K, reset)
    return [T for _ in range(t)]


class TestNonnegativeCertificate(unittest.TestCase):
    def test_zero_state_counterexample(self):
        # Phase 11 counterexample: T1 has zero columns, T2 maps to a zero state.
        T1 = [[0, 0], [0, 0]]
        T2 = [[1, 1], [0, 0]]
        log = [(1, 1), (1, 1)]
        votes = (0, 1)  # d = (-1, 1)
        self.assertEqual(forward_transitions(log, votes, [T1, T2]), 1)
        self.assertEqual(backward_transitions(log, votes, [T1, T2])[0], 0)
        # The safe wrapper falls back to exact forward replay.
        self.assertEqual(decide_transitions(log, votes, [T1, T2])[0], 1)
        self.assertEqual(decide_transitions(log, votes, [T1, T2], safe=False)[0], 0)

    def test_positive_columns_match_forward(self):
        rng = random.Random(11)
        for K in (2, 3):
            for t in range(1, 7):
                for _ in range(40):
                    transitions = []
                    for _ in range(t):
                        T = [[rng.randrange(3) for _ in range(K)] for _ in range(K)]
                        # force every column to have a positive entry
                        for j in range(K):
                            T[rng.randrange(K)][j] = 1
                        transitions.append(T)
                    log = [tuple(rng.randrange(1, 10) for _ in range(K)) for _ in range(t)]
                    votes = tuple(rng.randrange(2) for _ in range(K))
                    got = decide_transitions(log, votes, transitions)[0]
                    want = forward_transitions(log, votes, transitions)
                    self.assertEqual(got, want, (K, t, log, votes))

    def test_zero_columns_fall_back(self):
        rng = random.Random(12)
        K = 2
        for t in range(1, 5):
            transitions = []
            for _ in range(t):
                T = [[rng.randrange(2) for _ in range(K)] for _ in range(K)]
                transitions.append(T)
            # Ensure at least one zero column exists.
            transitions[0][0][0] = 0
            transitions[0][1][0] = 0
            log = [tuple(rng.randrange(1, 10) for _ in range(K)) for _ in range(t)]
            votes = tuple(rng.randrange(2) for _ in range(K))
            self.assertFalse(all(positive_columns(T) for T in transitions))
            self.assertEqual(decide_transitions(log, votes, transitions)[0],
                             forward_transitions(log, votes, transitions))

    def test_fixed_share_has_positive_columns(self):
        for K in (2, 3, 12):
            for reset in (1, 2, 32):
                T = step_matrix([1] * K, reset)
                self.assertTrue(positive_columns(T), (K, reset))
                for votes in itertools.product((0, 1), repeat=K):
                    log = [(1,) * K]
                    self.assertEqual(decide(log, votes, reset)[0],
                                     forward_transitions(log, votes, [T]))

    def test_existing_fixed_share_certificate_matches_replay(self):
        for K in (2, 3):
            for reset in (1, 2, 32):
                for t in range(0, 4):
                    for votes in itertools.product((0, 1), repeat=K):
                        log = [(1,) * K] * t
                        self.assertEqual(decide(log, votes, reset)[0],
                                         replay(log, votes, reset)[0])


if __name__ == "__main__":
    unittest.main()
