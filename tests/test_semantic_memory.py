import unittest
from src.baselines.semantic_memory import SemanticMemory
from types import SimpleNamespace


class SemanticMemoryTest(unittest.TestCase):
    def test_missing_fact_triggers_recovery(self):
        facts = [SimpleNamespace(entity="Ari", predicate="possesses", value="coins", source="s1")]
        raw = [SimpleNamespace(id="s1", speaker="Ari", text="I collect coins.", date="2023-01-01")]
        m = SemanticMemory(facts, raw)
        sig = m.uncertainty("Ari", "possesses", ["collect"])
        self.assertIn("needs_recovery", sig)
        out = m.acquire("Ari", "possesses", ["collect"], lambda *a, **k: raw)
        self.assertTrue(isinstance(out, tuple))
        self.assertTrue(out[0].recovered)


if __name__ == "__main__":
    unittest.main()
