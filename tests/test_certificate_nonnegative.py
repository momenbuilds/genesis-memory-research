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
        # Initial-state counterexample: T1 has zero columns, T2 maps to a zero state.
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


class TestInitialState(unittest.TestCase):
    def test_reproduced_nonuniform_counterexample(self):
        # P0.1 from the independent review: the old code summed b at exhaustion.
        log = [(1, 1)]
        votes = (0, 1)
        transitions = [[[1, 0], [0, 1]]]
        initial = [2, 1]
        self.assertEqual(forward_transitions(log, votes, transitions, initial), 0)
        self.assertEqual(decide_transitions(log, votes, transitions, initial), (0, 1))
        self.assertEqual(backward_transitions(log, votes, transitions, initial), (0, 1))

    def test_empty_history_nonuniform(self):
        for votes in itertools.product((0, 1), repeat=2):
            for initial in ([1, 0], [0, 1], [2, 1], [1, 3], [0, 0], [5, 2]):
                want = forward_transitions([], votes, [], initial)
                got = decide_transitions([], votes, [], initial)
                self.assertEqual(got, (want, 0), (votes, initial))

    def test_exhaustive_nonuniform_initial_positive_columns(self):
        for K in (2, 3):
            alphabet = list(itertools.product((1, 3), repeat=K))
            initials = [tuple(x) for x in itertools.product((0, 1, 2), repeat=K)
                        if any(x)]
            for t in range(0, 4):
                for log in itertools.product(alphabet, repeat=t):
                    for votes in itertools.product((0, 1), repeat=K):
                        for initial in initials:
                            # identity transitions have positive columns
                            transitions = [[[1 if i == j else 0 for j in range(K)]
                                            for i in range(K)] for _ in range(t)]
                            got = decide_transitions(log, votes, transitions, initial)
                            want = forward_transitions(log, votes, transitions, initial)
                            self.assertEqual(got[0], want, (K, t, log, votes, initial))
                            self.assertLessEqual(got[1], t)

    def test_randomized_positive_transitions_nonuniform_initial(self):
        rng = random.Random(21)
        for K in (2, 3):
            for t in range(0, 6):
                for _ in range(60):
                    transitions = []
                    for _ in range(t):
                        T = [[rng.randrange(3) for _ in range(K)] for _ in range(K)]
                        for j in range(K):
                            T[rng.randrange(K)][j] = 1
                        transitions.append(T)
                    log = [tuple(rng.randrange(1, 10) for _ in range(K)) for _ in range(t)]
                    votes = tuple(rng.randrange(2) for _ in range(K))
                    initial = [rng.randrange(0, 4) for _ in range(K)]
                    if not any(initial):
                        initial[rng.randrange(K)] = 1
                    got = decide_transitions(log, votes, transitions, initial)
                    want = forward_transitions(log, votes, transitions, initial)
                    self.assertEqual(got[0], want, (K, t, log, votes, initial))


class TestPositiveRowCondition(unittest.TestCase):
    def test_positive_rows_need_strict_initial(self):
        # Every row of T has a positive entry, but p0=(1,0) and T p0 = 0.
        T1 = [[0, 1], [0, 1]]  # every row positive, but T1 p0 = 0
        T2 = [[1, 1], [1, 1]]  # every row positive; T2^T d < 0
        log = [(1, 1), (1, 1)]
        votes = (0, 0)  # d = (-1, -1)
        initial = [1, 0]
        self.assertEqual(forward_transitions(log, votes, [T1, T2], initial), 1)
        self.assertEqual(backward_transitions(log, votes, [T1, T2], initial)[0], 0)
        # The safe wrapper uses positive columns, so it falls back and is exact.
        self.assertEqual(decide_transitions(log, votes, [T1, T2], initial)[0], 1)

    def test_positive_rows_with_strict_initial_are_safe(self):
        rng = random.Random(31)
        for K in (2, 3):
            for _ in range(50):
                T = [[rng.randrange(2) for _ in range(K)] for _ in range(K)]
                for i in range(K):  # every row has a positive entry
                    T[i][rng.randrange(K)] = 1
                p0 = [rng.randrange(1, 4) for _ in range(K)]  # strictly positive
                log = [tuple(rng.randrange(1, 10) for _ in range(K))]
                votes = tuple(rng.randrange(2) for _ in range(K))
                self.assertEqual(backward_transitions(log, votes, [T], p0)[0],
                                 forward_transitions(log, votes, [T], p0))
