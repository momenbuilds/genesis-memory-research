# Genesis v6 — architecture, mechanism, evidence

## What v6 changes

v5 (MemoryBench `genesis`) = turn-level documents with dates, equal-weight
0.5/0.5 BM25+dense hybrid, top-30 returned as MemoryBench result objects (the
reader receives a JSON array with scores/metadata). v4/v5 history: Phases 1–8.

**Genesis v6 (`genesis6` provider, MemoryBench) adds a context-formation
operator on top of the same turn index:**

1. **Coverage-aware primary selection** — primary turns taken by hybrid rank
   with a **per-session cap of 2** (so the 30 slots cover more distinct
   sessions instead of many turns from a few).
2. **Local-coherence expansion** — the immediate previous/next turn in the same
   session is added around the top-6 picks (dialogue context; the answer often
   sits next to the matching turn).
3. **Temporal rendering order** — selected turns ordered chronologically by
   date/session/position.
4. **Compact lossless rendering** — `formatContext` returns one
   `[date] speaker: text` line per turn, dropping retrieval diagnostics
   (scores, ids, metadata JSON). The raw turn text is unchanged (lossless for
   the chosen turns, lossy only in diagnostics).
5. **Provenance is recoverable** — every result keeps `sessionId` and
   `chunkIndex`, so the original turn can be retrieved exactly (recoverable
   compression); it is not shown to the reader to save tokens.

## Results (MemoryBench official framework; same reader/judge/embeddings)

Reader `deepseek-v4.1-flash-1214-uncensored`, judge `deepseek-v4.1-flash`,
embeddings `text-embedding-3-small`, LoCoMo prompts, `searchLimit=30`.

| set | provider | correct | accuracy | temporal | multi-hop | avg ctx tokens |
|---|---|---|---|---|---|---|
| dev 20 (conv-26 q0-19) | genesis (v5) | 14/20 | 0.70 | 9/10 | 3/8 | 6,366 |
| dev 20 | **genesis6** | **14/20** | **0.70** | 9/10 | 3/8 | **1,632** |
| dev 20 | rag | 10/20 | 0.50 | 6/10 | 3/8 | 5,435 |
| reserved 20 (conv-30 q20-39) | genesis (v5) | 16/20 | 0.80 | 13/13 | 2/6 | 6,421 |
| reserved 20 | **genesis6** | 15/20 | 0.75 | 12/13 | 2/6 | **1,640** |

**Attributable effect:** context tokens fall by **74%** (6,366→1,632 dev;
6,421→1,640 reserved) at *equal* dev accuracy and −1 question on reserved
(15 vs 16; a single-question difference, not significant at n=20). The token
reduction is mostly from the compact rendering (dropping JSON diagnostics) plus
the selection; our ablation could not separate the two (budget), but the
magnitude indicates the rendering is the larger part. Multi-hop accuracy is
unchanged (3/8 dev; 2/6 reserved): selection changes did not address the
reader-side aggregation failures (see COMPETITIVE_FAILURE_ANALYSIS.md).
Search latency rose (2.8 s→6.0 s on dev, partly concurrent load).

## Why this is not a breakthrough, and what would be

- The memory is still level-0/1 (raw turns; no atomic-fact extraction of our
  own). Supermemory's level-1 (atomic facts, 1,221 memories, 58% chars) is
  more compact per item but our analysis shows it only covers 3/18 literal
  gold answers and 38% of proper nouns; hybrid over chunks supplies the rest.
  A v6 with its own **task-aware extraction** (atomic facts + attribute
  summaries that preserve enumerable sets) is the natural next step, but our
  budget did not allow billing the extraction LLM calls.
- The math (§MEMORY_FORMATION_MATHEMATICS.tex) says: universal lossless
  semantic compression is impossible; for a finite query family the sufficient
  statistic is the answer vector (K bits) and the certificate union gives an
  exact droppable-row set; everything else is lossy summarisation. v6 is a
  lossy context quantiser with a measured rate (tokens) at equal distortion
  (accuracy), not a new information-theoretic object.
- Negative results preserved: interaction bonuses (Phase 6), adaptive
  expansion / confidence gating (Phase 4/5), executable memory checks
  (Phase 7), certificate-gated stopping on LongMemEval (Phase 5), coverage/
  neighbour/chronological selection for multi-hop (Phase 8).

## Ablations and what we would test with more budget

1. compact-rendering only (vs selection only vs both) — expected: compact
   drives the token win, selection drives coverage but not accuracy.
2. A two-pass reader: (a) extract relevant lines for the question, (b) answer
   from the extracted list — targets the multi-hop aggregation failures.
3. A stronger reader on the same 20+20 questions to separate reader error from
   memory error.
4. Extraction-quality controlled experiment on the same data with a
   query-family-aware extraction prompt (attribute/summary memories) — requires
   paid LLM calls (~$0.1–0.3 per conversation at current prices).
