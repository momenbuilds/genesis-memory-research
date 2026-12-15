"""Independent replication of the identity-uncertainty test with a fresh,
pre-committed seed (Phase 8). Uses phase7.identity.case and phase7.assignment."""
import json, hashlib, random, statistics
from pathlib import Path
from phase7.identity import case
D = Path("phase8")
key = bytes.fromhex((D/"seed_v2.txt").read_text().strip())
assert hashlib.sha256(key).hexdigest() == (D/"seed_v2.sha256").read_text().strip()
rng = random.Random(key)
rows = []
for mode in ("ring", "block"):
    for _ in range(60):
        rows.append(case(rng.getrandbits(64), 6, mode))
for n in (8, 16, 32, 64):
    for _ in range(10):
        rows.append(case(rng.getrandbits(64), n, "block", False))
def ans(x):
    # resolved (not None) and correct wrt possible-world truth; or abstained
    return x
main = [r for r in rows if r["mode"] in ("ring", "block") and r["n"] == 6]
def stats(rs):
    n = len(rs)
    return dict(n=n,
        interval_resolved=sum(1 for r in rs if r["relaxed"] is not None),
        matching_resolved=sum(1 for r in rs if r["conditional"] is not None),
        matching_wrong=sum(1 for r in rs if r["conditional"] is not None and r["conditional"] != r["truth"]),
        interval_wrong=sum(1 for r in rs if r["relaxed"] is not None and r["relaxed"] != r["truth"]),
        point_correct=sum(1 for r in rs if r["point"] == r["truth"]),
        corrupt_wrong=sum(1 for r in rs if r["corrupt_wrong"]),
        fallback_reads_mean=round(statistics.mean(r["fallback_reads"] for r in rs), 2),
        worlds_mean=round(statistics.mean(r["worlds"] for r in rs), 1))
out = {"main_n6": stats(main)}
for n in (8, 16, 32, 64):
    xs = [r for r in rows if r["n"] == n]
    out[f"scale_n{n}"] = dict(n=len(xs),
        box_width_mean=round(statistics.mean(r["box"][1]-r["box"][0] for r in xs), 1),
        exact_width_mean=round(statistics.mean(r["exact"][1]-r["exact"][0] for r in xs), 1))
with open(D/"identity_v2_results.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
json.dump(out, open(D/"identity_v2_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
