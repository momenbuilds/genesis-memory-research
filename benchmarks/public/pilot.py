"""Run from this directory. Arguments are a data cache path and a NEW output directory."""
from collections import Counter
from pathlib import Path
from urllib.request import urlretrieve
import csv
import hashlib
import json
import math
import platform
import random
import re
import statistics
import sys
import time

BASE = "https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/resolve/98d7416c24c778c2fee6e6f3006e7a073259d48f/"
FILES = {"s_cleaned": "d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442",
         "oracle": "821a2034d219ab45846873dd14c14f12cfe7776e73527a483f9dac095d38620c"}
WORD = re.compile(r"\w+")
METHODS = ["latest", "bm25", "user", "round_robin", "discount"]
BUDGETS = (1, 5, 10)


def digest(file):
    with open(file, "rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def fetch(cache, name):
    path = cache / f"longmemeval_{name}.json"
    if not path.exists():
        urlretrieve(BASE + path.name, path)
    if digest(path) != FILES[name]:
        raise ValueError(f"wrong file hash for {path}")
    return path


def stream(path):
    """Read public JSON array one object at a time."""
    decoder = json.JSONDecoder()
    buf = ""
    with open(path, encoding="utf-8") as source:
        assert source.read(1) == "["
        while block := source.read(2**20):
            buf += block
            while True:
                buf = buf.lstrip(" \n\r\t,")
                try:
                    item, pos = decoder.raw_decode(buf)
                except json.JSONDecodeError:
                    break
                yield item
                buf = buf[pos:]
    assert buf.strip() == "]"


def rank(question, messages):
    terms = set(WORD.findall(question.lower()))
    sizes, counts, freqs = [], [], Counter()
    for _, _, _, _, message in messages:
        words = WORD.findall(message.lower())
        sizes.append(len(words))
        hits = Counter(w for w in words if w in terms)
        counts.append(hits)
        freqs.update(hits.keys())
    n = len(messages)
    avg = sum(sizes) / n or 1
    idf = {w: math.log(1 + (n - f + .5) / (f + .5)) for w, f in freqs.items()}
    scores = [sum(idf[w] * f * 2.2 / (f + 1.2 * (.25 + .75 * size / avg))
                  for w, f in hits.items()) for size, hits in zip(sizes, counts)]
    newest = sorted(range(n), key=lambda i: messages[i][1:3], reverse=True)
    best = sorted(newest, key=scores.__getitem__, reverse=True)
    users = [i for i in best if messages[i][3] == "user"]
    depth, seen = {}, Counter()
    for i in best:
        session = messages[i][0]
        depth[i] = seen[session]
        seen[session] += 1
    rr = sorted(best, key=depth.__getitem__)
    # All scores are nonnegative. Earlier items in each session always rank
    # before later items, so the adaptive discount equals this static rerank.
    discount = sorted(best, key=lambda i: scores[i] / (1 + depth[i]), reverse=True)
    return sizes, dict(zip(METHODS, [newest, best, users, rr, discount]))


def evaluate(item):
    qid, kind = item["question_id"], item["question_type"]
    sessions = item["haystack_sessions"]
    dates = item["haystack_dates"]
    assert len(dates) == len(sessions)
    gold = [i for i, turn in enumerate(t for s in sessions for t in s) if turn.get("has_answer")]
    row = {"id": qid, "type": kind}
    if qid.endswith("_abs") or not gold:
        row["excluded"] = "abstention" if qid.endswith("_abs") else "unlabeled"
        return row
    messages = [(s, dates[s], j, t["role"], t["content"])
                for s, session in enumerate(sessions) for j, t in enumerate(session)]
    sizes, orders = rank(item["question"], messages)
    row.update(gold=gold, messages=len(messages), full_words=sum(sizes))
    for method, order in orders.items():
        row[method] = order[:max(BUDGETS)]
        row[method + "_words"] = [sizes[i] for i in row[method]]
    return row


def metrics(row, method, k):
    hit = len(set(row[method][:k]).intersection(row["gold"]))
    return int(hit == len(row["gold"])), hit / len(row["gold"]), sum(row[method + "_words"][:k])


def compare(rows):
    diff = [metrics(r, "round_robin", 5)[0] - metrics(r, "bm25", 5)[0] for r in rows]
    wins, losses = diff.count(1), diff.count(-1)
    n = wins + losses
    p = min(1., 2 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n)
    rng = random.Random(2718)
    boot = sorted(sum(rng.choices(diff, k=len(diff))) / len(diff) for _ in range(10000))
    delta = statistics.mean(diff)
    return dict(wins=wins, losses=losses, n=len(diff), p=p, difference=delta,
                ci=[boot[249], boot[9749]], met=(p < .05 and delta >= .02))


def run(cache, out, splits):
    cache.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=False)
    meta = dict(source=digest(__file__), protocol=digest(Path(__file__).with_name("PROTOCOL.md")),
                python=platform.python_version(), base=BASE, model=None, seed=2718)
    with (out / "summary.csv").open("x", newline="") as table:
        writer = csv.writer(table)
        writer.writerow(["split", "type", "n", "method", "k", "complete", "recall", "words"])
        for split in splits:
            file = fetch(cache, split)
            start = time.process_time()
            rows = []
            ids = set()
            with (out / f"{split}.jsonl").open("x") as raw:
                for item in stream(file):
                    row = evaluate(item)
                    assert row["id"] not in ids
                    ids.add(row["id"])
                    raw.write(json.dumps(row, separators=(",", ":")) + "\n")
                    if "excluded" not in row:
                        rows.append(row)
            assert len(ids) == 500
            meta[split] = dict(sha256=FILES[split], total=len(ids), included=len(rows),
                               cpu_seconds=time.process_time() - start)
            if split == "s_cleaned":
                meta["primary"] = compare(rows)
            for kind in ["all"] + sorted({r["type"] for r in rows}):
                sample = [r for r in rows if kind == "all" or r["type"] == kind]
                prefix = [split, kind, len(sample)]
                writer.writerow(prefix + ["none", 0, 0, 0, 0])
                writer.writerow(prefix + ["full", "all", 1, 1, statistics.mean(r["full_words"] for r in sample)])
                for k in BUDGETS if kind == "all" else [5]:
                    for method in METHODS:
                        columns = zip(*(metrics(r, method, k) for r in sample))
                        writer.writerow(prefix + [method, k] + [statistics.mean(col) for col in columns])
    (out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] or list(FILES))
