"""Secondary consistency checks on retained P1 evidence, no network needed."""
import csv
import hashlib
import json
import math
import pathlib
import sys

root = pathlib.Path(__file__).parent
data = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root / "results"
meta = json.loads((data / "metadata.json").read_text())
for name, field in (("pilot.py", "source"), ("PROTOCOL.md", "protocol")):
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == meta[field]
with (data / "summary.csv").open() as f:
    summary = list(csv.DictReader(f))
paired = {}
for name in ["s_cleaned", "oracle"]:
    records = [json.loads(line) for line in (data / (name + ".jsonl")).read_text().splitlines()]
    rows = [r for r in records if "excluded" not in r]
    assert len(records) == len(set(r["id"] for r in records)) == meta[name]["total"]
    assert len(rows) == meta[name]["included"]
    paired[name] = {r["id"] for r in rows}
    for r in rows:
        assert r["bm25"][0] == r["round_robin"][0] == r["discount"][0]
        for m in ("bm25","round_robin","discount","latest","user"):
            assert len(set(r[m])) == len(r[m]) == len(r[m+"_words"]) <= 10
            assert min(r[m]) >= 0 and max(r[m]) < r["messages"]
    for entry in summary:
        if entry["split"] != name:
            continue
        selected = [r for r in rows if entry["type"] in ("all",r["type"])]
        assert len(selected) == int(entry["n"])
        m = entry["method"]
        if m in ("none", "full"):
            continue
        k = int(entry["k"])
        stats = [[set(r["gold"]).issubset(r[m][:k]),
                  sum(i in r[m][:k] for i in r["gold"]) / len(r["gold"]),
                  sum(r[m+"_words"][:k])] for r in selected]
        for key, col in zip(["complete","recall","words"],zip(*stats)):
            assert math.isclose(float(entry[key]), math.fsum(col)/len(selected)), (entry,key)
    contrasts = [int(set(r["gold"]).issubset(r["round_robin"][:5])) -
                 int(set(r["gold"]).issubset(r["bm25"][:5])) for r in rows]
    print(name,len(rows),"wins",contrasts.count(1),"losses",contrasts.count(-1))
    if name == "s_cleaned":
        assert contrasts.count(1) == meta["primary"]["wins"]
        assert contrasts.count(-1) == meta["primary"]["losses"]
assert paired["s_cleaned"] == paired["oracle"]
