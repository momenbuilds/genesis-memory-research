import itertools
import math
import random
import unittest
from src.context.bounded import rectangular_extrema
from src.context.certificate import decide_transitions, backward_transitions, forward_transitions
from src.memory.filter import replay, transition


def brute_extrema(log, votes, lo, hi, reset):
    K = len(votes)
    vals = []
    entries = [[(lo[i][k], hi[i][k]) for k in range(K)] for i in range(len(log))]
    for choices in itertools.product(*[choices for row in entries for choices in row]):
        p = [1] * K
        for i, row in enumerate(log):
            e = choices[i * K:(i + 1) * K]
            p = transition([p[k] * e[k] for k in range(K)], reset)
        vals.append(sum((2 * v - 1) * p[k] for k, v in enumerate(votes)))
    return min(vals), max(vals)


class TestExactExtrema(unittest.TestCase):
    def test_rectangular_extrema_exact(self):
        rng = random.Random(3)
        for K in (2, 3):
            for t in range(1, 4):
                for reset in (1, 2, 32):
                    for _ in range(60):
                        log = [tuple(rng.randrange(1, 10) for _ in range(K))
                               for _ in range(t)]
                        votes = tuple(rng.randrange(2) for _ in range(K))
                        lo = [[rng.randrange(1, 5) for _ in range(K)] for _ in range(t)]
                        hi = [[rng.randrange(5, 10) for _ in range(K)] for _ in range(t)]
                        got = rectangular_extrema(log, votes, lo, hi, reset)
                        want = brute_extrema(log, votes, lo, hi, reset)
                        self.assertEqual(got, want, (K, t, reset, log, votes, lo, hi))

    def test_identity_extrema_bruteforce(self):
        import itertools as it
        from src.baselines.assignment import bounds
        rng = random.Random(5)
        for n in (3, 4):
            for _ in range(20):
                rows = []
                for i in range(n):
                    opts = sorted(set([i] + [rng.randrange(n) for _ in range(2)]))
                    vals = sorted(set([rng.randrange(1, 6) for _ in range(2)]))
                    rows.append((opts, vals))
                group = set(rng.sample(range(n), n // 2)) or {0}
                got = bounds(rows, group, True)
                worlds = []
                for perm in it.permutations(range(n)):
                    if all(perm[i] in rows[i][0] for i in range(n)):
                        vals = [rows[i][1] for i in range(n) if perm[i] in group]
                        worlds.extend(sum(x) for x in it.product(*vals))
                self.assertEqual(got, (min(worlds), max(worlds)), (n, rows, group))
                relaxed = bounds(rows, group, False)
                self.assertLessEqual(relaxed[0], got[0])
                self.assertGreaterEqual(relaxed[1], got[1])


if __name__ == "__main__":
    unittest.main()
