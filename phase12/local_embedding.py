"""Local CPU embedding providers (BGE/E5 ONNX) and matched retrieval study.

No network and no paid calls at benchmark time.  The BGE-base model/tokenizer
are the ones shipped with the self-hosted Supermemory store; BGE-small and
E5-small were downloaded once with huggingface_hub into the external cache.

Run with the ONNX venv:
  /Users/momen/.../memory/.genesis-cache/env-onnx/bin/python phase12/local_embedding.py
"""
import json, math, os, re, resource, sys, time
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / ".genesis-cache"
MODELS = {
    "bge-base-en-v1.5": CACHE / "sm-data" / "models" / "Xenova" / "bge-base-en-v1.5",
    "bge-small-en-v1.5": CACHE / "models" / "models--Xenova--bge-small-en-v1.5",
    "e5-small-v2": CACHE / "models" / "models--Xenova--e5-small-v2",
}
OUT = Path(__file__).resolve().parent
MEMBENCH = ROOT.parent / "memorybench" / "data" / "benchmarks" / "locomo" / "locomo10.json"
MAX_LEN = 512
BATCH = 16
KS = (5, 10, 20, 30, 60)
BGE_INSTR = "Represent this sentence for searching relevant passages: "


def find_model(root):
    """Return (onnx, tokenizer) under an explicit dir or a HF snapshot cache."""
    root = Path(root)
    if (root / "onnx" / "model_quantized.onnx").exists():
        return root / "onnx" / "model_quantized.onnx", root / "tokenizer.json"
    for p in sorted(root.glob("snapshots/*/onnx/model_quantized.onnx")):
        return p, p.parent.parent / "tokenizer.json"
    raise FileNotFoundError(root)


def session_date(conv, n):
    m = re.search(r"(\d+)\s+(\w+),?\s*(\d{4})", conv.get(f"session_{n}_date_time", ""))
    if not m:
        return ""
    months = ["january", "february", "march", "april", "may", "june", "july",
              "august", "september", "october", "november", "december"]
    mm = next((i + 1 for i, x in enumerate(months) if x.startswith(m.group(2).lower())), 1)
    return f"{m.group(3)}-{mm:02d}-{int(m.group(1)):02d}"


def gold_turns(qa):
    out = []
    for e in (qa.get("evidence") or []):
        m = re.match(r"D(\d+):(\d+)", e)
        if m:
            out.append((int(m.group(1)), int(m.group(2)) - 1))
    return out


class LocalEmbedder:
    def __init__(self, model_dir, pooling="mean", threads=4):
        onnx, tok = find_model(model_dir)
        t0 = time.perf_counter()
        self.tok = Tokenizer.from_file(str(tok))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        self.sess = ort.InferenceSession(str(onnx), sess_options=opts,
                                         providers=["CPUExecutionProvider"])
        self.pooling = pooling
        self.init_ms = (time.perf_counter() - t0) * 1000

    def _batch(self, texts, prefix):
        enc = [self.tok.encode(prefix + t) for t in texts]
        n = min(MAX_LEN, max(len(e.ids) for e in enc))
        ids = np.zeros((len(enc), n), dtype=np.int64)
        mask = np.zeros((len(enc), n), dtype=np.int64)
        for i, e in enumerate(enc):
            k = min(len(e.ids), n)
            ids[i, :k] = e.ids[:k]
            mask[i, :k] = e.attention_mask[:k]
        return ids, mask, np.zeros_like(ids)

    def embed(self, texts, prefix="", batch=BATCH):
        out = []
        for i in range(0, len(texts), batch):
            ids, mask, tt = self._batch(texts[i:i + batch], prefix)
            h = self.sess.run(None, {"input_ids": ids, "attention_mask": mask,
                                     "token_type_ids": tt})[0]
            if self.pooling == "cls":
                v = h[:, 0, :]
            else:
                m = mask[:, :, None].astype(np.float32)
                v = (h * m).sum(axis=1) / np.maximum(m.sum(axis=1), 1e-9)
            v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
            out.append(v.astype(np.float32))
        return np.concatenate(out, axis=0) if out else np.zeros((0, 768), dtype=np.float32)


def evaluate(ranks, qs, turns, only_multihop=False):
    idx = [i for i, q in enumerate(qs) if not only_multihop or q.get("category") == 1]
    key_to_i = {t["key"]: i for i, t in enumerate(turns)}
    rec = {k: [0, 0] for k in KS}
    mrr = []
    allcov = 0
    n = 0
    for i in idx:
        gold = [g for g in gold_turns(qs[i]) if g in key_to_i]
        if not gold:
            continue
        n += 1
        gset = {key_to_i[g] for g in gold}
        rk = ranks[i]
        for k in KS:
            rec[k][0] += len(gset & set(rk[:k]))
            rec[k][1] += len(gset)
        first = next((j + 1 for j, x in enumerate(rk) if x in gset), None)
        if first:
            mrr.append(1.0 / first)
        allcov += int(gset <= set(rk[:30]))
    return {"n": n, "recall": {k: round(v[0] / max(1, v[1]), 3) for k, v in rec.items()},
            "mrr": round(sum(mrr) / max(1, len(mrr)), 3), "all_gold_at_30": allcov}


def load_turns():
    data = json.load(open(MEMBENCH))
    item = next(x for x in data if x["sample_id"] == "conv-26")
    conv = item["conversation"]
    turns = []
    for s in range(1, 40):
        for j, m in enumerate(conv.get(f"session_{s}") or []):
            turns.append({"s": s, "j": j, "key": (s, j),
                          "text": f"[{session_date(conv, s)}] {m.get('speaker')}: {m.get('text', '')}"})
    return turns, item["qa"][:20]


CONFIGS = [
    ("bge-base-en-v1.5", "mean", BGE_INSTR, ""),
    ("bge-small-en-v1.5", "mean", BGE_INSTR, ""),
    ("e5-small-v2", "mean", "query: ", "passage: "),
]


def main():
    turns, qs = load_turns()
    texts = [t["text"] for t in turns]
    qtexts = [q["question"] for q in qs]
    out = {"turns": len(turns), "questions": len(qs), "models": {}}
    for name, pooling, qprefix, dprefix in CONFIGS:
        emb = LocalEmbedder(MODELS[name], pooling=pooling)
        emb.embed(["warmup"], prefix=qprefix, batch=1)
        t0 = time.perf_counter()
        T = emb.embed(texts, prefix=dprefix)
        batch_ms = (time.perf_counter() - t0) * 1000
        lat = []
        for q in qtexts:
            t = time.perf_counter()
            emb.embed([q], prefix=qprefix, batch=1)
            lat.append((time.perf_counter() - t) * 1000)
        Q = emb.embed(qtexts, prefix=qprefix)
        ranks, index_lat, e2e_lat = [], [], []
        for qv in Q:
            t = time.perf_counter_ns()
            scores = T @ qv
            order = np.argsort(-scores)
            index_lat.append((time.perf_counter_ns() - t) / 1e6)
            ranks.append(order.tolist())
        for q, qv in zip(qtexts, Q):
            t = time.perf_counter()
            qe = emb.embed([q], prefix=qprefix, batch=1)[0]
            scores = T @ qe
            np.argsort(-scores)[:30]
            e2e_lat.append((time.perf_counter() - t) * 1000)
        out["models"][name] = {
            "dim": int(T.shape[1]),
            "pooling": pooling,
            "query_prefix": qprefix,
            "document_prefix": dprefix,
            "cold_init_ms": round(emb.init_ms, 2),
            "batch_ingest_ms_419": round(batch_ms, 2),
            "batch_ms_per_text": round(batch_ms / len(texts), 3),
            "warm_query_ms": {"mean": round(float(np.mean(lat)), 3),
                              "median": round(float(np.median(lat)), 3),
                              "p95": round(float(np.percentile(lat, 95)), 3)},
            "index_only_ms": {"mean": round(float(np.mean(index_lat)), 4),
                              "p95": round(float(np.percentile(index_lat, 95)), 4)},
            "end_to_end_query_ms": {"mean": round(float(np.mean(e2e_lat)), 2),
                                    "median": round(float(np.median(e2e_lat)), 2),
                                    "p95": round(float(np.percentile(e2e_lat, 95)), 2)},
            "all_20": evaluate(ranks, qs, turns),
            "multi_hop": evaluate(ranks, qs, turns, True),
        }
    out["peak_rss_mib"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 1)
    out["remote_reference"] = {
        "text-embedding-3-small": {"all_gold_at_30": 15, "multi_hop_all_gold_at_30": 4,
                                   "recall30_all": 0.774, "multi_hop_mrr": 0.292},
        "text-embedding-3-large": {"all_gold_at_30": 13, "multi_hop_all_gold_at_30": 4,
                                   "recall30_all": 0.710, "multi_hop_mrr": 0.470},
        "source": "phase11/latency_index.json (cached vectors; same 419 turns/questions)",
    }
    json.dump(out, open(OUT / "local_embedding.json", "w"), indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
