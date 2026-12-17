import unittest
from src.baselines.context_budget import fit_turns, sentence_parents


class BudgetTest(unittest.TestCase):
    def test_sentence_reconstruction_respects_budget(self):
        p1 = {"id": "a", "text": "one two three"}
        p2 = {"id": "b", "text": "four five six seven"}
        sents = [{"parent": p1}, {"parent": p2}]
        out, used = sentence_parents(sents, 5)
        self.assertEqual([x["id"] for x in out], ["a"])
        self.assertLessEqual(used, 5)

    def test_turn_budget(self):
        turns = [{"id": "a", "text": "one two"}, {"id": "b", "text": "three four five"}]
        out, used = fit_turns(turns, 4)
        self.assertEqual(len(out), 1)
        self.assertLessEqual(used, 4)


if __name__ == "__main__":
    unittest.main()
