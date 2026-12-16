"""Offline verification for Phase 12: baselines + local embedding records."""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
env = os.environ.copy()
env["GENESIS_MB_RUNS"] = "/nonexistent/phase12-offline-check"
subprocess.run([sys.executable, "-B", str(ROOT / "phase12" / "conv42_baselines.py")],
               cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
b = json.load(open(ROOT / "phase12" / "conv42_baselines.json"))
assert b["arms"]["genesis7_dense"]["correct"] == 14
assert b["arms"]["genesis_c_hybrid"]["correct"] == 15
assert b["arms"]["rag"]["correct"] == 15
for pair in b["pairwise"].values():
    assert pair["sign_p"] == 1.0
local = json.load(open(ROOT / "phase12" / "local_embedding.json"))
assert set(local["models"]) >= {"bge-base-en-v1.5", "bge-small-en-v1.5", "e5-small-v2"}
for m in local["models"].values():
    assert m["end_to_end_query_ms"]["mean"] < 100
    assert m["all_20"]["all_gold_at_30"] <= 15
print("offline verification OK: conv-42 baselines 14/15/15 + local embedding records")
