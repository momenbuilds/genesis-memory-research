"""Precommit the ten-conversation, 20-questions-per-conversation LoCoMo subset."""
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "memorybench/data/benchmarks/locomo/locomo10.json"
OUT = Path(__file__).resolve().parent / "data" / "locomo_all20.json"
SRC_SHA = "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"
raw = SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SRC_SHA
data = json.loads(raw)
sub = []
for item in data:
    it = dict(item)
    it["qa"] = item["qa"][:20]
    sub.append(it)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(sub, indent=1))
print("conversations", len(sub), "questions", sum(len(x["qa"]) for x in sub))
print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
