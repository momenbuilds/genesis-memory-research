"""Offline local-embedding validation on the conv-41 dev questions (free)."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase12"))
from local_embedding import LocalEmbedder, MODELS, gold_turns, session_date  # noqa: E402

HERE = Path(__file__).resolve().parent
P = json.load(open(HERE / "dev_protocol.json"))
D = json.load(open(HERE / "data" / "locomo10.original.json"))
item = next(x for x in D if x["sample_id"] == P["conversation"])
conv = item["conversation"]
turns = []
for s in range(1, 60):
    for j, m in enumerate(conv.get(f"session_{s}") or []):
        turns.append({"key": (s, j), "text": f"[{session_date(conv, s)}] {m.get('speaker')}: {m.get('text','')}"})
qs = [item["qa"][i] for i in P["qa_indices_original"]]
key_to_i = {t["key"]: i for i, t in enumerate(turns)}
out = {"turns": len(turns), "questions": len(qs), "models": {}}
for name in ("bge-small-en-v1.5", "bge-base-en-v1.5"):
    emb = LocalEmbedder(MODELS[name], pooling="mean")
    emb.embed(["warmup"], prefix="", batch=1)
    t0 = time.perf_counter(); T = emb.embed([t["text"] for t in turns], prefix=""); ingest = (time.perf_counter()-t0)*1000
    qp = "Represent this sentence for searching relevant passages: "
    lat = []
    for q in qs:
        t = time.perf_counter(); emb.embed([q["question"]], prefix=qp, batch=1); lat.append((time.perf_counter()-t)*1000)
    Q = emb.embed([q["question"] for q in qs], prefix=qp)
    res = {"init_ms": round(emb.init_ms,1), "ingest_ms": round(ingest,1), "query_ms": {"mean": round(float(np.mean(lat)),2), "p95": round(float(np.percentile(lat,95)),2)}}
    for k in (20, 30):
        full = anyh = n = 0
        for qv, q in zip(Q, qs):
            gold = [key_to_i[g] for g in gold_turns(q) if g in key_to_i]
            if not gold: continue
            n += 1; top = set(np.argsort(-(T @ qv))[:k].tolist()); g=set(gold)
            full += int(g <= top); anyh += int(bool(g & top))
        res[f"all_gold@{k}"] = f"{full}/{n}"; res[f"any_gold@{k}"] = f"{anyh}/{n}"
    out["models"][name] = res
json.dump(out, open(HERE/"analysis"/"local_embedding_dev.json","w"), indent=1)
print(json.dumps(out, indent=1))
