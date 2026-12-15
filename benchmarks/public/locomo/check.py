"""Check retained P2 rows against aggregates without downloading source dialogues."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

root = Path(__file__).resolve().parent
data = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "results"
info = json.loads((data / "metadata.json").read_text())
for key, name in [("source","replicate.py"),("pilot","../pilot.py"),("protocol","PROTOCOL.md")]:
    assert hashlib.sha256((root/name).read_bytes()).hexdigest() == info[key]
records = [json.loads(row) for row in (data / "raw.jsonl").read_text().splitlines()]
assert len(set((r["id"], r["index"]) for r in records)) == len(records)
rows = [r for r in records if "excluded" not in r]
assert len(rows) == info["included"]
assert len(records) == len(rows) + sum(info["excluded"].values())
with (data / "summary.csv").open() as f:
    summary = list(csv.DictReader(f))
ids = set(r["id"] for r in rows)
assert len(ids) == 10
lookup = {}
for e in summary:
    who, m, k = e["id"], e["method"], e["cap"]
    if who == "macro":
        stats = [lookup[i, m, k] for i in ids]
    else:
        stats = []
        for r in rows:
            if r["id"] == who:
                turns, words = r[k][m]
                assert words <= int(k) and len(turns) == len(set(turns))
                hits = sum(i in turns for i in r["gold"])
                stats.append((hits==len(r["gold"]), hits/len(r["gold"]), words))
        assert len(stats)==int(e["n"])
    lookup[who,m,k] = values = list(map(statistics.mean,zip(*stats)))
    assert all(math.isclose(float(e[key]),value) for key,value in zip(("complete","recall","words"),values))
for i in ids:
    delta = lookup[i,"round_robin","128"][0] - lookup[i,"bm25","128"][0]
    assert math.isclose(info["differences"][i],delta)
assert math.isclose(info["difference"],statistics.mean(info["differences"].values()))
print("P2 aggregate check passed", len(rows), len(ids))
