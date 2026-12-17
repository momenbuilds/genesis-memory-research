import json, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class Phase18FinalTests(unittest.TestCase):
    def test_final_stats_reproduce_offline(self):
        p = ROOT / "phase18/reproduce_final.py"
        self.assertTrue(p.exists())
        r = subprocess.run([sys.executable, str(p)], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertIn("FINAL_STATS_REPRODUCED_OK", r.stdout)
        d = json.loads((ROOT / "phase18/results/final_results.json").read_text())
        self.assertEqual(d["systems"]["genesis7"]["correct"], 154)
        self.assertEqual(d["systems"]["supermemory"]["correct"], 159)
        self.assertEqual(d["paired"]["sign_p"], 0.4244)
        self.assertEqual(d["systems"]["genesis7"]["n"], 200)

    def test_cost_breakdown_within_guard(self):
        c = json.loads((ROOT / "phase18/results/cost_breakdown.json").read_text())
        self.assertLessEqual(c["current_ledger_usd"], 19.44)
        self.assertLessEqual(c["reconciled_usd"], 19.6995)

if __name__ == "__main__":
    unittest.main()
