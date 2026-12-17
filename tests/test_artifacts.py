import hashlib, json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P18 = ROOT / "evaluation"


class FinalArtifactTests(unittest.TestCase):
    def test_all20_subset(self):
        data = json.loads((P18 / "data/locomo_all20.json").read_text())
        self.assertEqual(len(data), 10)
        self.assertEqual([x["sample_id"] for x in data],
                         ["conv-26", "conv-30", "conv-41", "conv-42", "conv-43",
                          "conv-44", "conv-47", "conv-48", "conv-49", "conv-50"])
        self.assertTrue(all(len(x["qa"]) == 20 for x in data))
        self.assertEqual(sum(len(x["qa"]) for x in data), 200)
        self.assertEqual(hashlib.sha256((P18 / "data/locomo_all20.json").read_bytes()).hexdigest(),
                         "5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7")

    def test_conv41_fact_artifact_schema(self):
        d = json.loads((P18 / "data/facts/conv-41.json").read_text())
        c = d["conversations"]["conv-41"]
        self.assertTrue(c["complete"])
        self.assertEqual(len(c["sessions"]), 32)
        facts = []
        for key, s in c["sessions"].items():
            self.assertTrue(s["complete"], key)
            self.assertEqual(s["session_id"], key)
            for t in s["turns"]:
                for f in t.get("facts", []):
                    facts.append(f)
                    self.assertTrue(f.get("object"))
                    self.assertIn("supported", f)
                    self.assertIn("speaker_ok", f)
                    self.assertEqual(f.get("sessionId"), key)
        self.assertEqual(len(facts), 2478)
        self.assertGreater(sum(bool(f["supported"]) for f in facts), 0)

    def test_protocol_fixed_before_final(self):
        text = (P18 / "PROTOCOL.md").read_text()
        self.assertIn("5e9f58a18dc349a390b80b7fb46bc0b9863f4598648d58b338449d08cc9fdde7", text)
        self.assertIn("conv-41", text)
        self.assertIn("19.44", text)

    def test_sm_store_verification_if_present(self):
        p = P18 / "results/sm_verify.json"
        if not p.exists():
            self.skipTest("SM verification record not generated yet")
        v = json.loads(p.read_text())
        self.assertEqual(v["source_sha256"], "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4")
        self.assertEqual(len(v["namespaces"]), 10)
        self.assertTrue(all(n["ids_exact"] and n["actual_docs"] == n["expected_docs"]
                            for n in v["namespaces"].values()))


if __name__ == "__main__":
    unittest.main()
