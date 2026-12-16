# Genesis v7 latency and local-index study (Phase 11, offline)

No paid calls.  Turn vectors and query vectors are read from the existing
content-addressed embedding cache; `phase11/latency_index.py` reproduces the
numbers.  Questions are the 20 dev questions (conv-26 q0-19); the turn index is
the same 419 turns used by the Phase-9 recall probe.  `searchLimit` is 30.

## Results

| embedding provider | dim | stored | save | cold load | index-only mean / p95 | all-gold@30 | multi-hop all-gold@30 | multi-hop MRR |
|---|---|---|---|---|---|---|---|---|
| text-embedding-3-small | 1536 | 2.46 MiB | 1.2 ms | 1.3 ms | 0.11 / 0.14 ms | 15/20 | 4/8 | 0.292 |
| text-embedding-3-large | 3072 | 4.91 MiB | 3.7 ms | 6.4 ms | 0.51 / 1.39 ms | 13/20 | 4/8 | 0.470 |

Recall@30 is 0.774 (small) and 0.710 (large) over all 20 questions; multi-hop
recall@30 is 0.647 for both.  The matched architecture is identical; only the
embedding provider differs.  Large improves multi-hop MRR (0.292 -> 0.470) but
does not improve all-gold@30 and is twice the storage/index cost.  There is no
accuracy evidence here for switching the deployed v7 provider.

## What dominates search latency

The archived MemoryBench reports measure Genesis v7 **search** at 3,990 ms
(dev) and 3,007 ms (reserved).  That path includes a remote
`text-embedding-3-small` query call.  The index itself (cosine scan + top-30
over 419 turns, float32, persistent `.npy`) is **0.1 ms mean** (small) and
**0.5 ms mean** (large).  Persisting the turn matrix costs 2.5/4.9 MiB for this
conversation; cold load is 1.3/6.4 ms.

So the v7 latency problem is **the embedding round-trip**, not vector search.
At this corpus size a brute-force scan is already far below 1 ms.  An
approximate index (IVF/HNSW) is unnecessary for a single conversation; it only
matters at a much larger number of turns, where memory and update policy also
change.

## Local-embedding reference

The self-hosted Supermemory store measured in Phase 10 searches its local
`bge-base-en-v1.5` memories at 145 ms (dev) / 70 ms (reserved) mean.  That is a
different store and architecture, not a matched Genesis arm, but it shows that a
local embedding model on this machine is in the tens-to-low-hundreds of ms,
versus seconds for the remote call.  A local embedding provider is therefore the
single highest-value latency change; persistent turn embeddings remove the
re-ingest cost, and index search is already negligible.

## Reproduce

```bash
python3 -B phase11/latency_index.py    # uses cached vectors only; fails if a vector is missing
```

The script intentionally refuses to call the paid embedding API when a vector is
not cached.  The archive does not ship the embedding cache (AGENTS.md keeps
caches outside the archive).

## Persistent embedding cache (implemented)

The MemoryBench `genesis7` provider now caches every text embedding by
`SHA-256(model, text)` under `GENESIS_EMBED_CACHE` (default
`../.genesis-cache/embed-cache`) and uses batches of 16.  This removes repeated
embedding cost across runs and made the independent conv-42 retry possible after
the first attempt hit an ingestion timeout.  It does **not** remove the latency
of embedding a new query; the independent run measured 1.07 s mean search
(vs 3.0–4.0 s in the earlier dev/reserved reports), so remote embedding is still
the dominant term.  Cached vectors are the reason the index study can be
reproduced offline.
