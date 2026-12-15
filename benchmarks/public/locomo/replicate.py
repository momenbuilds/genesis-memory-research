"""Independent conversation-level check. See PROTOCOL.md."""
import collections
import csv
import itertools
import json
from pathlib import Path
import platform
import random
import re
import statistics
import sys
import time
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import pilot

URL = "https://raw.githubusercontent.com/snap-research/locomo/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376/data/locomo10.json"
HASH = "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"
BUDGETS = (64, 128, 256)
METHODS = ("latest", "bm25", "round_robin", "discount", "speaker")


def messages(conversation):
    rows, ids = [], {}
    for key, turns in conversation.items():
        if not re.fullmatch("session_[0-9]+", key):
            continue
        sid = int(key.split("_")[1])
        for j, turn in enumerate(turns):
            assert turn["dia_id"] not in ids
            ids[turn["dia_id"]] = len(rows)
            speaker = turn["speaker"]
            rows.append((sid, sid, j, speaker, speaker + " " + turn["text"]))
    return rows, ids


def select(order, sizes, budget):
    picked, words = [], 0
    for i in order:
        if words + sizes[i] <= budget:
            picked.append(i)
            words += sizes[i]
            if words == budget:
                break
    return picked, words


def normalized(text):
    return " " + " ".join(pilot.WORD.findall(text.lower())) + " "


def questions(sample):
    conv = sample["conversation"]
    rows, ids = messages(conv)
    speakers = (conv["speaker_a"], conv["speaker_b"])
    for j, q in enumerate(sample["qa"]):
        record = dict(id=sample["sample_id"], index=j, category=q["category"])
        evidence = q.get("evidence")
        if q["category"] == 5:
            yield dict(record, excluded="adversarial")
            continue
        if not evidence or not isinstance(evidence, list) or not all(isinstance(t, str) and t in ids for t in evidence):
            yield dict(record, excluded="missing_or_unresolved")
            continue
        sizes, orders = pilot.rank(q["question"], rows)
        names = [s for s in speakers if normalized(s) in normalized(q["question"])]
        orders["speaker"] = [i for i in orders["bm25"] if len(names) != 1 or rows[i][3] == names[0]]
        record["filtered"] = len(names) == 1
        record["gold"] = sorted(set(ids[t] for t in evidence))
        for cap in BUDGETS:
            record[str(cap)] = {m: select(orders[m], sizes, cap) for m in METHODS}
        yield record


def aggregate(records, method, cap):
    chosen = []
    for record in records:
        ids, words = record[str(cap)][method]
        assert words <= cap and len(ids) == len(set(ids))
        gold = set(record["gold"])
        chosen.append([int(gold.issubset(ids)), len(gold.intersection(ids))/len(gold), words])
    return [statistics.mean(col) for col in zip(*chosen)]


def report(raw, out):
    clusters, exclusions = collections.defaultdict(list), collections.Counter()
    for row in raw:
        if "excluded" in row:
            exclusions[row["excluded"]] += 1
        else:
            clusters[row["id"]].append(row)
    assert len(clusters) == 10
    with (out / "summary.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id","n","method","cap","complete","recall","words"])
        for cap in BUDGETS:
            for m in METHODS:
                means = []
                for group, records in clusters.items():
                    means.append(aggregate(records, m, cap))
                    writer.writerow([group, len(records), m, cap] + means[-1])
                writer.writerow(["macro",sum(map(len,clusters.values())),m,cap]+[statistics.mean(c) for c in zip(*means)])
    differences = [aggregate(rows,"round_robin",128)[0] - aggregate(rows,"bm25",128)[0]
                   for rows in clusters.values()]
    d = statistics.mean(differences)
    null = [statistics.mean(a * b for a,b in zip(signs,differences))
            for signs in itertools.product((-1,1), repeat=len(clusters))]
    p = sum(abs(x) >= abs(d) - 1e-12 for x in null) / len(null)
    rng = random.Random(31415)
    boot = sorted(statistics.mean(rng.choices(differences,k=10)) for _ in range(10000))
    return dict(excluded=exclusions, included=sum(map(len, clusters.values())), difference=d,
                differences=dict(zip(clusters,differences)), p=p, met=d<=-.02 and p<.05,
                ci=[boot[249],boot[9749]])


def run(cache, out):
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / "locomo.json"
    if not file.exists():
        urlretrieve(URL, file)
    if pilot.digest(file) != HASH:
        raise ValueError("dataset digest mismatch")
    out.mkdir(parents=True, exist_ok=False)
    start = time.process_time()
    with (out / "raw.jsonl").open("x") as f:
        for sample in json.loads(file.read_bytes()):
            for row in questions(sample):
                f.write(json.dumps(row, separators=(",",":"))+"\n")
    with (out / "raw.jsonl").open() as f:
        result = report(map(json.loads, f), out)
    result.update(dataset=URL, sha256=HASH, source=pilot.digest(__file__),
                  pilot=pilot.digest(pilot.__file__), protocol=pilot.digest(ROOT/"PROTOCOL.md"),
                  python=platform.python_version(), model=None, seed=31415,
                  cpu_seconds=time.process_time()-start)
    (out/"metadata.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
