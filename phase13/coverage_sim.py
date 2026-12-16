"""Offline coverage-retrieval simulation on the conv-41 development set.

No network and no paid calls.  Compares dense top-k, hybrid top-k and the
coverage union (±2-turn expansion + BM25 sweep, 14k char cap) by gold-turn
coverage.  Uses the local bge-small ONNX model as the dense encoder.
"""
import json, math, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "phase12"))
from local_embedding import LocalEmbedder, MODELS, gold_turns, session_date  # noqa: E402

PROTO = json.load(open(Path(__file__).resolve().parent / "dev_protocol.json"))
DATA = Path(__file__).resolve().parent / "data" / "locomo10.original.json"
OUT = Path(__file__).resolve().parent / "analysis"
OUT.mkdir(exist_ok=True)
KS = (5, 10, 20, 30, 60)


def load():
    data = json.load(open(DATA))
    item = next(x for x in data if x["sample_id"] == PROTO["conversation"])
    conv = item["conversation"]
    turns = []
    for s in range(1, 60):
        for j, m in enumerate(conv.get(f"session_{s}") or []):
            turns.append({"s": s, "j": j, "key": (s, j),
                          "text": f"[{session_date(conv, s)}] {m.get('speaker')}: {m.get('text', '')}"})
    qs = [item["qa"][i] for i in PROTO["qa_indices_original"]]
    return turns, qs


def tokenize(t):
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2]


def bm25(turns, query, k1=1.5, b=0.75):
    docs = [tokenize(t["text"]) for t in turns]
    N = len(docs)
    avg = sum(len(d) for d in docs) / max(1, N)
    df = {}
    for d in docs:
        for w in set(d):
            df[w] = df.get(w, 0) + 1
    q = tokenize(query)
    scores = np.zeros(N)
    for i, d in enumerate(docs):
        tf = {}
        for w in d:
            tf[w] = tf.get(w, 0) + 1
        for w in q:
            if w not in tf:
                continue
            idf = math.log(1 + (N - df.get(w, 0) + 0.5) / (df.get(w, 0) + 0.5))
            scores[i] += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(d) / avg))
    return scores


def coverage_at(ranks, qs, turns, k):
    key_to_i = {t["key"]: i for i, t in enumerate(turns)}
    full = anyhit = n = 0
    for rank, q in zip(ranks, qs):
        gold = [g for g in gold_turns(q) if g in key_to_i]
        if not gold:
            continue
        n += 1
        g = {key_to_i[x] for x in gold}
        got = set(rank[:k])
        full += int(g <= got)
        anyhit += int(bool(g & got))
    return {"n": n, "full": full, "any": anyhit}


def main():
    turns, qs = load()
    emb = LocalEmbedder(MODELS["bge-small-en-v1.5"], pooling="mean")
    T = emb.embed([t["text"] for t in turns], prefix="")
    Q = emb.embed([q["question"] for q in qs], prefix="Represent this sentence for searching relevant passages: ")
    by_s = {}
    for i, t in enumerate(turns):
        by_s.setdefault(t["s"], []).append(i)
    res = {"turns": len(turns), "questions": len(qs), "arms": {}}
    for arm in ("dense20", "dense30", "hybrid30", "coverage"):
        ranks = []
        for qv, q in zip(Q, qs):
            dense = T @ qv
            bm = bm25(turns, q["question"])
            bn = bm / bm.max() if bm.max() > 0 else bm
            hy = 0.7 * dense + 0.3 * bn
            if arm == "dense20":
                rank = np.argsort(-dense)[:20].tolist()
            elif arm == "dense30":
                rank = np.argsort(-dense)[:30].tolist()
            elif arm == "hybrid30":
                rank = np.argsort(-hy)[:30].tolist()
            else:
                base = np.argsort(-hy)[:20].tolist()
                seen = set(base)
                order = list(base)
                for i in base[:12]:
                    s = turns[i]["s"]
                    for j in by_s[s]:
                        if abs(turns[j]["j"] - turns[i]["j"]) <= 2 and j not in seen:
                            seen.add(j)
                            order.append(j)
                lex = np.argsort(-bm)[:60].tolist()
                for j in lex:
                    if j not in seen:
                        seen.add(j)
                        order.append(j)
                capped, chars = [], 0
                for j in order:
                    if chars + len(turns[j]["text"]) > 14000:
                        continue
                    capped.append(j)
                    chars += len(turns[j]["text"])
                rank = capped
            ranks.append(rank)
        res["arms"][arm] = {f"full@{k}": coverage_at(ranks, qs, turns, k) for k in KS}
        for cat in (1, 2, 4):
            sub = [(r, q) for r, q in zip(ranks, qs) if q.get("category") == cat]
            if sub:
                res["arms"][arm][f"cat{cat}"] = {f"full@{k}": coverage_at([r for r, _ in sub], [q for _, q in sub], turns, k) for k in KS}
    json.dump(res, open(OUT / "coverage_simulation.json", "w"), indent=1)
    for arm, v in res["arms"].items():
        print(arm, {k: (x["full"], x["any"], x["n"]) for k, x in v.items() if "full" in x})
        print("  cat1", {k: (x["full"], x["n"]) for k, x in v.get("cat1", {}).items() if "full" in x})


if __name__ == "__main__":
    main()
