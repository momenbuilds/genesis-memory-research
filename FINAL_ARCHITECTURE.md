# Final architecture (Genesis v7) — what survived, what was retired

## Phase-18 final status (2026-12-17)

**Frozen final architecture: Genesis v7 — compact dense turn memory.**
Phase-18 evaluated the structured-extraction arm-C (`genesis_facts`: DeepSeek
D1 fact extraction + fact index + coverage raw fallback) on the disjoint
conv-41 dev60 protocol: 35/60 (58.3%) vs v7's 44/60 (73.3%) at 705 vs 1,635
context tokens.  Arm-C was rejected; semantic extraction remains unvalidated
end-to-end.  The final matched all-ten-conversation evaluation (200 questions)
scored v7 154/200 (77.0%) vs self-hosted Supermemory 159/200 (79.5%);
paired 10-15, sign p=0.424, conversation-cluster bootstrap 95% CI
[-5.0, 0.0] pp; v7 uses 39% fewer context tokens.  There is no claim of
beating Supermemory.

Persistent assets: the embedding cache (`text-embedding-3-small`, content
hash keyed) persists turn vectors across processes; Phase-18 invented no new
retrieval layer beyond v7.  The tested/rejected components (sentence
multi-vector, coverage retrieval, query-conditioned compiler, local encoders,
rule-fact and LLM-fact semantic layers) remain documented in
`NEGATIVE_RESULTS.md` and phase12–17 records.  Harness repair: checkpoint
dedupe/coalescing (`phase18/memorybench_patch/`).  SDK: `sdk/genesis_memory.py`
provides the dependency-free illustrative memory API used by CI.

## Genesis v7 (deployable core) = **compact dense turn memory**

1. **Index** — one document per conversation turn: `[YYYY-MM-DD] Speaker: text`,
   provenance kept as (sessionId, chunkIndex).  (Turn-level indexing: retained
   from v5/v6.)
2. **Retrieve** — **pure dense** cosine over turn embeddings
   (`text-embedding-3-small`), top-k = the benchmark's searchLimit (30).
   **BM25 is removed from the ranking**: at turn level with a question-only
   query, lexical overlap on the question's surface words drowns the semantic
   matches (gold-turn recall@30: dense 0.65 vs hybrid 0.35, multi-hop, dev).
3. **Render** — compact `[date] speaker: text` lines (no scores/metadata JSON);
   original evidence text unchanged; provenance recoverable.
4. **Answer** — the benchmark's standard reader prompt (LoCoMo/Mem0 prompt;
   LongMemEval CoT prompt on that benchmark) with the unchanged reader model.

No certificate layer, no ledger, no neighbour expansion, no session cap, no
chronological reordering, no adaptive expansion, no confidence gating in this
core: each failed to show a measurable benefit and was retired (see
NEGATIVE_RESULTS.md).

## Evidence (MemoryBench, LoCoMo, same reader/judge/questions, searchLimit 30)

Supermemory uses its own local `bge-base-en-v1.5` embeddings and extraction;
Genesis rows use `text-embedding-3-small`. Reader and judge are identical
across every row.

| set | system | correct | acc | multi-hop | temporal | avg ctx tok | MemScore |
|---|---|---|---|---|---|---|---|
| dev 20 (conv-26 q0-19) | rag (chunked hybrid) | 10/20 | 0.50 | 3/8 | 6/10 | 5,435 | 50%/2935ms/5435 |
| dev 20 | genesis (hybrid+JSON) | 14/20 | 0.70 | 3/8 | 9/10 | 6,366 | 70%/2814ms/6366 |
| dev 20 | genesis_c (hybrid+compact) | 14/20 | 0.70 | 3/8 | 9/10 | 1,607 | 70%/2208ms/1607 |
| dev 20 | genesis6 (v6 select+compact) | 14/20 | 0.70 | 3/8 | 9/10 | 1,632 | 70%/6047ms/1632 |
| dev 20 | **genesis7 (dense+compact)** | **18/20** | **0.90** | **7/8** | 9/10 | 1,614 | 90%/3990ms/1614 |
| reserved 20 (conv-30 q20-39) | genesis | 16/20 | 0.80 | 2/6 | 13/13 | 6,421 | 80%/4057ms/6421 |
| reserved 20 | genesis6 | 15/20 | 0.75 | 2/6 | 12/13 | 1,640 | 75%/2371ms/1640 |
| reserved 20 | **genesis7** | **18/20** | **0.90** | **4/6** | 13/13 | 1,728 | 90%/3007ms/1728 |
| dev 20 | supermemory (self-hosted, existing DB) | 16/20 | 0.80 | 6/8 | 8/10 | 2,446 | 80%/145ms/2446 |
| reserved 20 | **supermemory (self-hosted, existing DB)** | **18/20** | **0.90** | 4/6 | 13/13 | 3,089 | 90%/70ms/3089 |
| independent conv-42 20 (q0-19) | genesis7 (precommitted) | 14/20 | 0.70 | 3/5 | 10/11 | 1,504 | 70%/1069ms/1504 |
| independent conv-42 20 | genesis_c hybrid | 15/20 | 0.75 | 5/5 | 8/11 | 1,522 | 75%/1078ms/1522 |
| independent conv-42 20 | rag | 15/20 | 0.75 | 3/5 | 11/11 | 8,309 | 75%/1792ms/8309 |

Paired: dev v7 − genesis = +4 wins/0 losses (18 vs 14, sign p=0.125);
reserved v7 − genesis = +2/0 (18 vs 16, sign p=0.50); pooled 6-0 (sign
p=0.031 — dev was used to find the change, so the reserved-only number is the
independent one; suggestive, not strong at n=20).

## Ablations (the missing formatting ablation and the retrieval ablation)

**Formatting vs selection (dev 20, same hybrid ranking):**
- JSON rendering 6,366 tok → compact rendering 1,607 tok (**−74.7%**), accuracy
  14/20 both.  ⇒ **the entire token win is the compact rendering.**
- Adding the v6 selection (session cap 2 + neighbour turns + chronological):
  1,632 tok, 14/20 — **no accuracy and no token gain** → retired.

**Retrieval component (dev 20):** 0.5/0.5 hybrid 14/20 → pure dense 18/20
(multi-hop 3/8→7/8).  Retrieval probe (conv-26, 419 turns, dev questions):
| ranker | all rec@30 | multi-hop rec@30 | multi-hop all-gold@30 | multi-hop MRR |
|---|---|---|---|---|
| hybrid 0.5/0.5 (small) | 0.61 | 0.35 | 1/8 | 0.18 |
| pure dense (small) | 0.77 | 0.65 | 4/8 | 0.29 |
| hybrid 0.5/0.5 (large) | 0.65 | 0.41 | 2/8 | 0.19 |
| pure dense (large) | 0.71 | 0.65 | 4/8 | 0.47 |

## Reasoning diagnostics (dev 20, same retrieved 30 turns or gold turns)

| arm | all 20 | multi-hop 8 | temporal 10 | what it tests |
|---|---|---|---|---|
| full (30 retrieved turns, compact) | 13/20 | 3/8 | 9/10 | baseline |
| **gold (annotated evidence turns only)** | **17/20** | **8/8** | 8/10 | oracle ceiling |
| two_pass (extract statements → answer) | 12/20 | 4/8 | 7/10 | hierarchical aggregation |
| ledger (decompose → fill {value,evidence} → answer) | 14/20 | 4/8 | 9/10 | evidence ledger |
| ledger_det (ledger + deterministic union/count) | 14/19 | 4/7 | 9/10 | + deterministic combine |

Reading: the reader answers **8/8 multi-hop given gold turns** → competence is
not the limit; turn-level evidence recall is (gold turns present in 30 returned:
5/17 = 29%; all present 1/8). The ledger and two-pass layers do **not** beat
full context (they add calls/tokens) → not adopted. With dense-only retrieval
(v7) multi-hop rises to 7/8 on dev and 4/6 reserved — consistent with the
recall diagnosis.

## Retired mechanisms (with evidence)

- certificate-gated stopping / adaptive context expansion on LongMemEval (no
  accuracy or token gain; Phase 4/5), confidence-gated expansion, v6
  coverage/neighbour/chronological selection (Phase 8/9 ablation), executable
  "conditional" memory lookups (6/18 pilot; Phase 7), adaptive interaction
  bonuses (Phase 6), executable-memory checks vs decision file (Phase 7),
  BM25 in turn-level ranking (Phase 9 recall probe).

## What remains open / honest limits

- n = 20 dev + 20 reserved, one reader, one judge, one run; verdicts suggestive
  not definitive; reserved-only paired result p=0.5.
- v7 is a **retrieval/format fix**, not a new memory-formation mechanism;
  the ledger/aggregation idea did not produce measurable gains here.
- **Matched Supermemory comparison is now complete (Phase 10).** Same reader,
  judge, prompts, searchLimit=30 and 40 questions, over the existing self-hosted
  DB with no re-ingestion. Genesis v7 36/40 (0.90) vs Supermemory 34/40 (0.85);
  paired dev 3-1 (p=0.625), reserved 0-0 (p=1.000; both 18/20 with the same two
  multi-hop misses), pooled 3-1 (p=0.625) — **no statistically detectable
  difference**. Genesis needs 1,614/1,728 context tokens vs 2,446/3,089;
  Supermemory search is 145/70 ms vs 3,990/3,007 ms (local embeddings).
  Supermemory local remains a strong comparator, not a beaten baseline.
- **Conversation-level generalisation is not uniform (Phases 11–12).** A
  precommitted conv-42 sample gives v7 14/20 (0.70; Wilson [0.48,0.86]).
  Matched baselines on the same questions score 15/20: compact hybrid (1,522
  tokens, multi-hop 5/5) and standard RAG (8,309 tokens, temporal 11/11);
  paired differences vs v7 are p=1.0.  Thus 0.90 on conv-26/30 and 0.70 on
  conv-42, with no v7 advantage on the third conversation.  The compact hybrid
  is the stronger compact arm there; this is architecture/conversation-
  dependent, not uniform generalisation.
- **Latency (Phase 11, offline).** Index-only top-30 over 419 turns is 0.11 ms
  (small) / 0.51 ms (large) mean; persistent float32 matrices are 2.46/4.91 MiB
  and load in 1.3/6.4 ms.  The 3–4 s v7 search is the remote embedding call, not
  the index.  A local embedding provider and persisted turn vectors are the
  actionable latency work; approximate indexing is unnecessary at this scale.
