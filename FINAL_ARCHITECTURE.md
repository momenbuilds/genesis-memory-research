# Final architecture: Genesis v7

## Deployable system

Genesis v7 is deliberately small: each turn is a memory, retrieved densely
and rendered compactly.

1. **Index** — one document per conversation turn:
   `[YYYY-MM-DD] Speaker: text`, preserving provenance as
   (session, turn/dia id). One turn is one searchable memory.
2. **Embed** — `text-embedding-3-small`; vectors are cached by content hash so
   ingest and repeated evaluation pay only for new text.
3. **Retrieve** — pure dense cosine similarity, top 30. BM25 is not used in the
   ranking: at turn level with a question-only query it reduced multi-hop
   recall.
4. **Render** — compact `[date] speaker: text` lines, no metadata JSON and no
   scores. Original evidence text is unchanged; provenance is recoverable.
5. **Answer** — the unchanged standard LoCoMo reader prompt and binary judge.
   No neighbour expansion, extraction layer, certificate gate, or adaptive
   rule is applied.

Persistent assets are the content-addressed embedding cache and the source
dataset; the retrieval index itself is built in memory for a run. The SDK in
`sdk/genesis_memory.py` is a small dependency-free interface example for tests
and demonstrations, not the evaluated dense system.

## Why this is the final design

Development and frozen partitions never produced a significant improvement
over v7 from a more elaborate candidate:

- **Structured extraction + fact index (arm-C)**: conv-41 dev60 scored 35/60
  (58.3%) vs v7 44/60 (73.3%) at 705 vs 1,635 context tokens; rejected.
  Structurally valid extraction was not enough for reliable end-to-end memory.
- **Reader prompt rewrite (v8)**: 45/60 vs 44/60; not adopted.
- **Coverage retrieval (v9)**: 46/60 at 2.5× context, p=0.69; not adopted.
- **Query-conditioned compiler (v10)**: failed the precommitted offline
  coverage gate; stopped before paid evaluation.
- **Sentence multi-vector indexing (v11)**: its reported sentence gain was
  withdrawn after a budget-reconstruction defect; unconfirmed.
- **Rule-fact semantic memory (v12)**: tied v7 14/30 on the list pilot.
- **RAG baseline**: 81/120 vs v7 86/120 on the frozen six at 5.4× context.
- **Local encoders**: fast query time, but no validated reader-level accuracy
  gain; not adopted.

Frozen six-conversation result (120 questions, same reader/judge): v7
**86/120 (71.7%)**, compact hybrid **80/120 (66.7%)**, RAG **81/120 (67.5%)**.
Development conv-41 (60 questions): v7 **44/60**, self-hosted Supermemory
**44/60**.

## Final matched comparison

All ten LoCoMo conversations, first 20 questions each (200 questions),
matched reader/judge/prompts/top-30 retrieval:

| system | correct | accuracy | avg context tokens | mean search |
|---|---:|---:|---:|---:|
| Genesis v7 | 154/200 | 77.0% | 1,605 | 1.79 s |
| Supermemory self-hosted | 159/200 | 79.5% | 2,636 | 0.87 s |

Paired 10 wins / 15 losses / 175 ties, exact sign p=0.4244; conversation-cluster
bootstrap 95% CI for the difference [-5.0, 0.0] pp. The final result is a
statistical tie on accuracy with different cost profiles; no superiority is
claimed. Full details: `SUPERMEMORY_COMPARISON.md`, `FINAL_RESEARCH_REPORT.md`.

## Harness repair retained

The evaluation harness checkpoint layer was fixed without changing completed
results: repeated primitive arrays are deduplicated with a backward-compatible
table (869 MB → 9.5 MB prototype; final checkpoints 4.9–11 MB), JSON is compact,
writes use temp-file + rename, and saves coalesce to at most one in-flight
write plus one dirty follow-up per run. `flush()` waits for convergence and
reports write errors. Patch record: `evaluation/memorybench_patch/`.
