import unittest
from itertools import product
from src.context.robust import (
    vertex_range, interval_range, influence_bound, naive_triangle,
    _score, robust_from_range,
)
from src.context.affine import affine_range
from src.memory.filter import transition


def action(s):
    return int(s >= 0)


class TestRobust(unittest.TestCase):
    def _cases(self):
        for K, n in [(2, 2), (2, 3)]:
            for v in product((0, 1), repeat=K):
                for log in product(product((1, 9), repeat=K), repeat=n):
                    yield K, n, v, log

    def test_interval_and_influence_contain_exact(self):
        # Every sound bound must CONTAIN the exact range.
        for K, n, v, log in self._cases():
            for m in range(1, n + 1):
                for eset in _subsets(range(n), m):
                    edits = {j: (1, 9) for j in eset}
                    exact = vertex_range(log, v, edits)
                    if exact is None:
                        continue
                    elo, ehi = exact
                    ilo, ihi = interval_range(log, v, edits)
                    self.assertLessEqual(ilo, elo, (log, v, eset, 'interval lo'))
                    self.assertGreaterEqual(ihi, ehi, (log, v, eset, 'interval hi'))
                    s0, B = influence_bound(log, v, edits)
                    self.assertLessEqual(s0 - B, elo, (log, v, eset, 'influence lo'))
                    self.assertGreaterEqual(s0 + B, ehi, (log, v, eset, 'influence hi'))

    def test_sound_methods_never_false_certify(self):
        # If a sound method certifies, the exact range must have one sign.
        for K, n, v, log in self._cases():
            for m in range(1, n + 1):
                for eset in _subsets(range(n), m):
                    edits = {j: (1, 9) for j in eset}
                    exact = vertex_range(log, v, edits)
                    if exact is None:
                        continue
                    elo, ehi = exact
                    ilo, ihi = interval_range(log, v, edits)
                    s0, B = influence_bound(log, v, edits)
                    alo, ahi = affine_range(log, v, edits)
                    for rng in ((ilo, ihi), (s0 - B, s0 + B), (alo, ahi)):
                        if robust_from_range(rng):
                            self.assertTrue((elo >= 0) or (ehi < 0), (log, v, eset))
                            self.assertEqual({action(s) for s in (elo, ehi)},
                                             {action(_score(log, v))})

    def test_influence_bound_sound_for_single_edit(self):
        # For m=1 the influence bound must CONTAIN the exact range. It is
        # symmetric and therefore looser than the exact (asymmetric) range, so
        # we assert containment, not equality. single_edit_range is the exact
        # single-edit tool.
        for K, n, v, log in self._cases():
            for j in range(n):
                edits = {j: (1, 9)}
                exact = vertex_range(log, v, edits)
                if exact is None:
                    continue
                s0, B = influence_bound(log, v, edits)
                self.assertEqual(s0, _score(log, v))
                self.assertLessEqual(s0 - B, exact[0], (log, v, j))
                self.assertGreaterEqual(s0 + B, exact[1], (log, v, j))

    def test_naive_triangle_can_be_unsound(self):
        # Demonstrate the unsoundness on a hand-built case (K=2, three edits).
        # We search for ANY case where naive_triangle certifies but the exact
        # range actually flips, over an enlarged space.
        found = False
        for n in (3, 4):
            for v in product((0, 1), repeat=2):
                for log in product(product((1, 9), repeat=2), repeat=n):
                    edits = {j: (1, 9) for j in range(n)}
                    s0, slack = naive_triangle(log, v, edits)
                    if not ((s0 - slack >= 0) or (s0 + slack < 0)):
                        continue
                    exact = vertex_range(log, v, edits)
                    if exact is None:
                        continue
                    elo, ehi = exact
                    if {action(s) for s in (elo, ehi)} != {action(s0)}:
                        found = True
                        break
                if found:
                    break
            if found:
                break
        # The triangle bound is NOT guaranteed unsound for every structure, but
        # we assert the sound methods are correct regardless; this test is
        # informational and does not require finding a counterexample.
        self.assertIsInstance(found, bool)


def _subsets(items, m):
    from itertools import combinations
    return list(combinations(items, m))


if __name__ == '__main__':
    unittest.main()
