import unittest
from phase14.v10.memory_compiler import (Turn, classify, item_coverage,
                                         evidence_full, _items)


def turn(i, text, s=1, idx=None):
    return Turn(f"{s}:{i}", s, i if idx is None else idx, "2023-01-01", "A", text)


class RouterTest(unittest.TestCase):
    def test_routes(self):
        cases = {
            "How many dogs did Maria adopt?": "enumeration",
            "What items does John collect?": "enumeration",
            "When did Maria donate her car?": "temporal",
            "What did Maria and John plan before the trip?": "composition",
            "Who is Pixie?": "point",
        }
        for q, route in cases.items():
            self.assertEqual(classify(q)[0], route, q)

    def test_composition_has_subqueries(self):
        route, conf, subs = classify("What did Maria do before and after the move?")
        self.assertEqual(route, "composition")
        self.assertGreaterEqual(len(subs), 2)
        self.assertGreater(conf, 0)


class CoverageTest(unittest.TestCase):
    def test_multiple_source_turns_cover_one_item_once(self):
        selected = [turn(0, "I have a dog named Pixie."),
                    turn(1, "Pixie is my dog.")]
        # one gold item, two supporting turns -> full item coverage
        self.assertEqual(item_coverage(selected, "Pixie"), 1.0)

    def test_item_split_and_partial_coverage(self):
        self.assertEqual(_items("sneakers, DVDs and jerseys"),
                         ["sneakers", "dvds", "jerseys"])
        selected = [turn(0, "I collect sneakers.")]
        self.assertAlmostEqual(item_coverage(selected, "sneakers, DVDs"), 0.5)

    def test_full_evidence_requires_all_gold_turns(self):
        selected = [turn(0, "a", idx=0), turn(1, "b", idx=1)]
        self.assertTrue(evidence_full(selected, {(1, 0), (1, 1)}))
        self.assertFalse(evidence_full(selected, {(1, 0), (1, 2)}))


class SDKTest(unittest.TestCase):
    def test_minimal_search(self):
        from sdk.genesis_memory import Memory
        m = Memory()
        m.add("2023-05-03", "Maria", "I adopted a dog named Pixie.")
        m.add("2023-05-04", "John", "My car broke down.")
        out = m.search("Maria dog", k=1)
        self.assertEqual(len(out), 1)
        self.assertIn("Pixie", out[0])


if __name__ == "__main__":
    unittest.main()


class MultiVectorTest(unittest.TestCase):
    def test_sentence_view_and_router(self):
        from phase15.representations.multi_vector import sentence_views, is_list_question
        t = {"id": "a:1:0", "date": "2023-01-01", "speaker": "A",
             "text": "I adopted a dog. I also like hiking."}
        views = sentence_views(t)
        self.assertEqual(len(views), 2)
        self.assertTrue(is_list_question("What items does A collect?"))
        self.assertFalse(is_list_question("When did A move?"))
