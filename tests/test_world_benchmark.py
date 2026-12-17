import unittest
from src.baselines.world_benchmark import build, build_world, validate, render, queries
from src.baselines.fact_index import FactIndex, FactRecord


class WorldIntegrityTest(unittest.TestCase):
    def test_generated_world_attribution_and_evidence(self):
        modes = build(1601, ["B_multi_separate_sentences", "E_unrelated"])
        for m in modes:
            self.assertEqual(m["validation_errors"], [])
            for q in m["questions"]:
                self.assertTrue(q["evidence"], q["question"])
            for c in m["counterfactual"]:
                vals = [v for k, v in c.items() if k != "question"]
                self.assertTrue(all(vals), c)

    def test_fact_index_enumeration_with_provenance(self):
        facts = build_world(1601)
        render(facts, "A_one_per_turn", __import__("random").Random(1))
        idx = FactIndex([FactRecord(f.entity, f.predicate, f.value, f.event_time,
                                    f.valid_from, f.valid_to, f.speaker, f.negated,
                                    f.modality, f.source_turn) for f in facts])
        vals = idx.values("Ari", "possesses")
        self.assertEqual(len(vals), 4)
        self.assertTrue(idx.sources("Ari", "possesses"))


if __name__ == "__main__":
    unittest.main()
