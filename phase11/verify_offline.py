"""Offline verification of the Phase-10/11 archived evidence.

No network and no paid calls.  Proves that the paired analysis does not need the
external sibling MemoryBench checkout by pointing GENESIS_MB_RUNS at a
nonexistent path.
"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
env = os.environ.copy()
env["GENESIS_MB_RUNS"] = "/nonexistent/phase11-offline-check"
subprocess.run([sys.executable, "-B", str(ROOT / "phase10" / "analyze_matched.py")],
               cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
r = json.load(open(ROOT / "phase10" / "matched_results.json"))
assert r["arms"]["dev"]["correct"] == {"genesis7": 18, "supermemory": 16}
assert r["arms"]["reserved"]["correct"] == {"genesis7": 18, "supermemory": 18}
assert r["pooled"]["correct"] == {"genesis7": 36, "supermemory": 34}
assert abs(r["pooled"]["sign_test_p"] - 0.625) < 1e-12

subprocess.run([sys.executable, "-B", str(ROOT / "phase11" / "analyze_failures.py")],
               cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
f = json.load(open(ROOT / "phase11" / "failure_analysis.json"))
assert f["conv-30-q4"]["mb-res-genesis7"]["correct"] is False
assert f["conv-30-q11"]["mb-p10-sm-res"]["correct"] is False
assert not f["conv-30-q4"]["mb-res-genesis7"]["keyword_items"]["dance competition"]
assert f["conv-30-q4"]["mb-p10-sm-res"]["keyword_items"]["dance competition"]

print("offline verification OK: phase10 paired stats + phase11 failure audit")
