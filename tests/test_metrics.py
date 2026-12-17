import unittest
from src.baselines.metrics import items, coverage, evidence_recall, evidence_precision


class MetricTest(unittest.TestCase):
    def test_alias_and_number_words(self):
        self.assertEqual(coverage("her mother", "Maria had dinner with her mom")["semantic"], 1.0)
        self.assertEqual(coverage("two", "I have 2 dogs")["semantic"], 1.0)

    def test_list_items(self):
        self.assertEqual(items("sneakers, DVDs and jerseys"), ["sneakers", "dvds", "jerseys"])

    def test_literal_vs_semantic(self):
        c = coverage("a doll, a film camera", "I had a doll and a camera with film as a child")
        self.assertEqual(c["semantic"], 1.0)
        self.assertLess(c["literal"], 1.0)

    def test_evidence_metrics(self):
        gold = {(2, 1), (2, 2)}
        sel = ["c:2:1", "c:2:2", "c:3:0"]
        self.assertAlmostEqual(evidence_recall(sel, gold), 1.0)
        self.assertAlmostEqual(evidence_precision(sel, gold), 2 / 3)


if __name__ == "__main__":
    unittest.main()


class SignTest(unittest.TestCase):
    def test_examples(self):
        from src.baselines.paired_test import sign_test
        self.assertAlmostEqual(sign_test(1, 7), 0.0703125)
        self.assertEqual(sign_test(0, 0), 1.0)
        self.assertAlmostEqual(sign_test(5, 5), 1.0)
