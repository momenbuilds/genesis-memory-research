import unittest
from itertools import product
from src.context.influence import (
    influences, single_edit_range, edit_robust, forward_states, multi_edit_bound,
)
from src.context.certificate import decide
from src.memory.filter import transition


def unnormalized_score(log, votes, reset=32):
    p = [1] * len(votes)
    for row in log:
        p = transition([x * l for x, l in zip(p, row)], reset)
    yes = sum(a for a, b in zip(p, votes) if b)
    return 2 * yes - sum(p)


def action_of(score):
    return int(score >= 0)


class TestInfluence(unittest.TestCase):
    def test_influence_identity_exhaustive(self):
        # For every small log, every event j, the linear form sum I_j[k] e_j[k]
        # equals the exact unnormalized score.
        for k, n in [(2, 2), (2, 3), (3, 2)]:
            logs = list(product(product((1, 2, 3), repeat=k), repeat=n))
            for v, r in product(product((0, 1), repeat=k), (1, 2, 32)):
                for log in logs:
                    I = influences(log, v, r)
                    self.assertEqual(len(I), n)
                    for j in range(n):
                        s = sum(i * e for i, e in zip(I[j], log[j]))
                        self.assertEqual(s, unnormalized_score(log, v, r),
                                         (log, v, r, j))

    def test_single_edit_range_exhaustive(self):
        for k, n in [(2, 2), (2, 3)]:
            logs = list(product(product((1, 2, 3), repeat=k), repeat=n))
            for v, r in product(product((0, 1), repeat=k), (1, 2, 32)):
                for log in logs:
                    for j in range(n):
                        lo, hi = single_edit_range(log, v, j, r, 1, 3)
                        scores = []
                        for e in product((1, 2, 3), repeat=k):
                            mutated = log[:j] + (e,) + log[j + 1:]
                            scores.append(unnormalized_score(mutated, v, r))
                        self.assertEqual(lo, min(scores), (log, v, r, j))
                        self.assertEqual(hi, max(scores), (log, v, r, j))
                        self.assertEqual(edit_robust(log, v, j, r, 1, 3),
                                         len({action_of(s) for s in scores}) == 1)

    def test_robustness_matches_replay_decision(self):
        # When no edit flips the decision, edit_robust is True and the original
        # decision equals every mutated decision.
        log = [(9, 1), (9, 1), (1, 9)]
        v = (1, 0)
        base = action_of(unnormalized_score(log, v))
        for j in range(len(log)):
            robust = edit_robust(log, v, j)
            mutated_actions = set()
            for e in product((1, 9), repeat=2):
                m = list(log)
                m[j] = e
                mutated_actions.add(action_of(unnormalized_score(m, v)))
            self.assertEqual(robust, mutated_actions == {base})

    def test_multi_edit_bound_sound(self):
        # A certified multi-edit robustness must imply no combined flip.
        for log in ([(9, 1), (9, 1), (9, 1), (1, 9)], [(9, 1), (1, 9), (9, 1)]):
            for v in ((1, 0), (0, 1)):
                edits = {0: (1, 9), 1: (1, 9)}
                cert = multi_edit_bound(log, v, edits)
                worst = set()
                for e0, e1 in product(product((1, 9), repeat=2), repeat=2):
                    m = list(log)
                    m[0], m[1] = e0, e1
                    worst.add(action_of(unnormalized_score(m, v)))
                if cert is not None:
                    self.assertEqual(cert, worst == {action_of(unnormalized_score(log, v))})
                else:
                    # declined to certify due to cap; brute force still sound
                    pass


if __name__ == '__main__':
    unittest.main()
