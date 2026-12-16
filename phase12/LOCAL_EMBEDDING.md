# Local CPU embedding provider (BGE-base/bge-small/E5-small)

Implemented in `phase12/local_embedding.py` with ONNX Runtime CPU on the Intel
i9 / Radeon 2019 Mac (no MLX, no Apple Silicon assumption).  The BGE-base
model/tokenizer are exactly the ones shipped with the self-hosted Supermemory
store; bge-small and E5-small were downloaded once into the external model cache.
No paid calls.

## Benchmark (conv-26, 419 turns, 20 dev questions, searchLimit 30)

| model | dim | cold init | batch 419 | warm query | end-to-end query | index-only | all-gold@30 | multi-hop all-gold | multi-hop MRR |
|---|---|---|---|---|---|---|---|---|---|
| bge-base-en-v1.5 | 768 | 473 ms | 19.5 s | 17.0 ms | 14.6 ms | 0.080 ms | 14/20 | 4/8 | 0.313 |
| bge-small-en-v1.5 | 384 | 260 ms | 5.9 s | 4.7 ms | 4.8 ms | 0.093 ms | 14/20 | 3/8 | 0.238 |
| E5-small-v2 | 384 | 178 ms | 6.9 s | 6.5 ms | 5.6 ms | 0.078 ms | 14/20 | 4/8 | 0.270 |
| remote text-embedding-3-small | 1536 | — | — | — | 3–4 s* | 0.11 ms | 15/20 | 4/8 | 0.292 |
| remote text-embedding-3-large | 3072 | — | — | — | 3–4 s* | 0.51 ms | 13/20 | 4/8 | 0.470 |

`*` Archived MemoryBench search mean (includes the remote embedding round-trip),
not a local measurement.  Peak RSS for the Python/ONNX process: 487 MiB.

Query prefixes: BGE models use the documented retrieval instruction
`Represent this sentence for searching relevant passages: `; E5 uses
`query: `/`passage: `.  The remote vectors are the Phase-11 cached study.
All local models use mean pooling (CLS was worse in the earlier run).

## Trade-off decision

Local bge-base and E5-small are **4.8–14.6 ms end-to-end** vs **3–4 s** remote,
with index time already sub-millisecond.  Cold init is <0.5 s; batch ingestion is
5.9–19.5 s for 419 turns (local CPU is slower than the remote embedding API at
ingest).  But every local model loses at least one all-gold@30 question
(14 vs 15) and bge-small loses a multi-hop question (3/8 vs 4/8).  The remote
model also has the best multi-hop MRR (0.292 small; local base 0.313, E5 0.270).

**Not adopted.**  The speed win is large, but the retrieval trade-off is real and
we did not run a paid reader comparison.  The instruction not to adopt a faster
model without measuring accuracy damage therefore applies.  Recommended next
step if reader budget exists: run v7 with local bge-base/E5 on the same 20 dev
questions and compare reader accuracy, not only recall.  Do not switch the
deployed provider on these numbers alone.

## Reproduce

```
# one-time model download (external cache)
huggingface-cli download Xenova/bge-small-en-v1.5 onnx/model_quantized.onnx tokenizer.json config.json
huggingface-cli download Xenova/e5-small-v2 onnx/model_quantized.onnx tokenizer.json config.json
.genesis-cache/env-onnx/bin/python phase12/local_embedding.py
```

Model base: `.genesis-cache/sm-data/models/Xenova/bge-base-en-v1.5` (shipped with
Supermemory Local).  The archive does not carry model weights; the script
documents the download.
