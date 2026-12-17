# PROJECT_STATE — Genesis (updated 2026-12-17, Phase 18 in progress)

Compact resume file. Read this first, then `PHASE_12_HANDOFF.md` and
`phase12/CLAIMS_REGISTER.md`. Historical detail: `PHASE_2..11_HANDOFF.md`.

## Current milestone

**Phase 17 complete for its precommitted stage.** Phase-16 sentence-budget
defect reproduced; sentence gain withdrawn. Actual FactIndex API tested
(40/40 unique, 320/320 repeated oracle, provenance 320/320). Real extraction audit
on 100 LoCoMo turns: precision .464 / recall .394, speaker 1.00, unsupported 0;
batch extractor failed 224/260 requests. Rule-fact v12 tied v7 14/30. v7 remains
default; v11/v12 unconfirmed; sealed LongMemEval-S not opened. Phase-17 spend
0.9028 (Stage-B cap exceeded by .1528; recorded). Ledger 8.4387; reconciled
8.5685. Read `PHASE_17_HANDOFF.md`.

## Phase 18 (in progress)

Diagnostics (run record `phase17/results/extraction_diagnostics.json`, code
`d9a4cc5`, cap \$0.20): prior extraction failure was **output-budget
starvation, not task incapacity**. `D1` DeepSeek `reasoning="none"`,
`max_tokens=2000`, array output: 5/5 parse, 25 facts, support/speaker 1.00,
1597 completion tokens, \$0.00044/turn. `D2` reasoning="high"+6000: 35 facts
but 4x cost (\$0.02474). `D3` Haiku 3000 array: 33 facts, support 32,
\$0.00427. `D4` Haiku JSONL 2600: 28 facts, \$0.00402. `D5` 10-turn batch:
0/10 parse (`finish_reason=length`) — rejected. Chosen arm-C extractor:
D1 config; 555-turn eval projected ≈\$0.25 (Haiku ≈\$0.47). Cash increment was
\$0.00603 (cached reruns); the \$0.064545 in the run record includes
\$0.033357 spent before it started. Caveat: `assess()` support is an object
substring check, not semantic entailment — usefulness must be proven in the
tournament, with raw-turn fallback.

Reservation accounting: `reserve_within`/`release` verified correct by
rid in an isolated cache (cap message and release both correct); the lingering
\$0.001365 outstanding is an orphan from a killed process and expires by TTL
(900 s), not a leak. Outstanding must be 0 before arm-C spend.

Smoke run `smoke-gf-1` (arm C, `--runs-dir /tmp/genesis-facts-smoke`): first
`--force` attempt hit the 900 s timeout mid-ingest; resume without `--force`
finished ingest+indexing for the checkpoint's existing target set, then sat
CPU-bound (~107%) at ~20 GiB RSS rewriting the 869 MB checkpoint with no phase
progress. Root cause is the `CheckpointManager.save()` promise queue serially
re-serializing the whole checkpoint (`JSON.stringify(..., null, 2)` per queued
save), not a hidden phase — `Orchestrator.ingest` runs `["ingest","indexing"]`
only. Resumed run also proved the checkpoint is permanently capped: an old
checkpoint without a stored limit targets only already-started questions
(`Only processing 758 already-started questions`), so it can never reach 1986.
Process killed; `smoke-gf-1` recorded as capped at 758 questions
(conv-26/30/41/42 complete, conv-43 1/242, conv-44..50 unstarted). Scope-correct
smoke needs a fresh run id.

Arm-C probe (`/tmp/arm-c-probe.ts`, in-process, conv-26, warm embed cache,
spend ≈\$0): ingest 1381 ms → `factChunks 1707` in `${containerTag}::facts`,
`rawChunks 419` in `${containerTag}`, `documentIds 2126` (1707+419). Search
path verified: all 4 sample questions (`research?`, `LGBTQ?`, `identity?`,
`camping?`) took the **fact branch, zero fallback**; top scores 0.625 / 0.853 /
0.616 / 0.810 vs gate 0.30. Top-1 correctness 3/4; `What did Caroline research?`
returned `...is going to do some research` (0.625) at rank 1 with the true
`Caroline is researching adoption agencies` (0.499) at rank 2 — real but
recoverable recall@1 miss, answer present at k=5. Noise query `zzzz-no-such-term`
top 0.255 < 0.30 gate ⇒ default search would fall back to raw. All results
expose `.content` string ⇒ reader prompt compatible. Latency: cold query
~0.7–1.5 s (embedding API), warm 6–8 ms; ingest warm 1.4 s. Retrieval/gate
behaviour now proven; no tuning done on results.

### Phase 18 progress (resumed 2026-12-17 ~15:25 local)

- Ledger at resume **9.0835** (Phase-18 facts extraction for conv-26/30/41 done,
  conv-41 complete 32/32 sessions, 2478 facts; conv-42 partial kept, process
  stopped). Reconciled = ledger + 0.1298; guard 19.44; absolute cap 19.6995.
- Checkpoint fix (memorybench commit `fc4a6dd` + uncommitted coalescing patch):
  repeated primitive arrays deduped (869 MB -> 9.5 MB, 9 MB real smoke
  checkpoint), compact JSON, atomic tmp+rename, save coalescing (one in-flight
  + one dirty follow-up), flush rethrows errors. Tested round-trip, legacy
  pretty JSON, crash leftover, error recovery (`ALL CHECKPOINT TESTS PASS`).
- Self-hosted Supermemory server restarted with accounting env (localhost:6767,
  `.genesis-cache/sm-data`). Found and repaired locomo0/session_1 contamination
  (stray `2022-01-01 Alice: hello` prefix); submitted all missing sessions for
  locomo3..9 (conv-42/43/44/47/48/49/50; 203 docs total incl. repair); all ten
  namespaces have exact IDs and matching content (rstrip for one trailing
  space). Background memory agents draining (must wait: doc status done is not
  extraction completion). Script `phase18/sm_sync.py`; verification
  `phase18/results/sm_verify.json`.
- All-ten LoCoMo first-20-per-conversation subset created
  (`phase18/data/locomo_all20.json`, 200 q, sha 5e9f58a1...; composition 79
  multi-hop / 86 temporal / 31 open-domain / 4 single-hop). Precommit protocol
  and runs after dev arm-C selection. Supermemory existing provider mapping
  extended to all 10 namespaces.
- Arm-C (`genesis_facts`) dev conv-41 60 q eval pending (provider fixed to
  ingest only current session's fact chunks; prior aborted run = embeddings
  only). v7 dev reference 44/60.
- Sealed LongMemEval-S still not opened.
- Must do: wait SM extraction stable; arm-C dev; freeze candidate; run all20
  v7 + SM matched; write final docs/PDF/ZIP; push repo.

## Prior milestone

**Phase 13 complete on branch `deepseek-phase13` (from Phase 12).**
Frozen six: v7 86/120 (71.7%), hybrid 80/120 (66.7%), RAG 81/120 (67.5%).
Read
`phase13/PHASE_13_HANDOFF.md` and `phase13/PHASE13_FAILURE_ANALYSIS.md` first.

### Phase 13 so far
- Verified accounting at resume: ledger 5.5966; final Phase-13 ledger 6.9933
  (+0.1298 = 7.1231). Guard 19.44; absolute cap 19.6995.
- Failure audit (no paid calls): dominant mechanism is incomplete evidence
  coverage on list/count questions (12/34 errors; all had strict-subset gold
  items in context), then temporal granularity (9), entity/commonsense (8),
  true retrieval misses (5).
- Development partition created: conv-41, 60 precommitted questions
  (`phase13/dev_protocol.json`), disjoint from frozen six.
- Candidate arms: `genesis8` (rewritten reader prompt) and `genesis9`
  (coverage retrieval: hybrid + ±2-turn windows + lexical sweep). Offline
  simulation on conv-41: full-gold@30 37/60 → 40/60, @60 → 43/60.
- Coverage mathematics written and compiled (`phase13/COVERAGE_MATH.tex`).
- OpenCode context configured 128k + auto-compaction (restart pending).

## Prior milestone

**Phase 12 (independent verification, local embeddings, matched baseline,
final consolidation) complete.** Branch `deepseek-phase12` from Phase 11.

### P0 correctness
- Fixed `decide_transitions`/`backward_transitions` initial-state bug: the
  exhaustion test is `b^T p_0`, not `sum(b)`. Reproduced counterexample
  (`log=[(1,1)]`, `votes=(0,1)`, `T=I`, `p0=[2,1]`) now returns 0; exhaustive,
  randomized and empty-history tests added. **43 offline tests pass** (Phase-14 suite added; 31 + initial-state
  tests).
- Coding theorem corrected: entropy bound needs fixed-length/uniquely decodable
  codes; one-shot non-prefix distinct codewords can beat `log2|X|` (1,2,2,3,3
  average 2.2 < log2 5). `H(Y)` is an expected/asymptotic rate, not a literal
  one-shot bit count.
- Future usefulness corrected: not `I(X;Q_future)` (questions can be independent
  of history yet require it); primary objective is expected task risk;
  `I(Y_Q;M|Q)`/`I(X;M|Q)` are surrogates.
- Bit complexity includes emission magnitudes:
  `L_t=O(log K + t(log(Kr)+log E))`; state/matrix storage `O(KL_t)`/`O(K^2L_t)`.
- Coupled robustness envelope can be exponential; independent rectangular boxes
  have exact two-endpoint extrema (Phase-6 audit), so no exponential lower bound
  for that model. No novelty claimed for standard results.
- Main LaTeX documents compile (Tectonic): `VERIFIED_PROOFS.pdf`,
  `MEMORY_FORMATION_MATHEMATICS.pdf`, `MATHEMATICAL_CONTRIBUTIONS.pdf`, plus
  wrapped phase4/5/6 PDFs in `phase12/compiled/`.

## Current strongest architecture

**Genesis v7 = dense-only turn retrieval + compact `[date] speaker: text`
rendering + unchanged reader.** See `FINAL_ARCHITECTURE.md`. It is *not* a
universal winner; conversation variance is material.

## Latest results (MemoryBench LoCoMo, matched harness)

| set | v7 dense | compact hybrid | RAG | Supermemory local | ctx tokens v7 |
|---|---|---|---|---|---|
| dev 20 (conv-26) | 18/20 | 14/20 | 10/20 | 16/20 | 1,614 |
| reserved 20 (conv-30) | 18/20 | 15/20 | — | 18/20 | 1,728 |
| pooled dev+res | 36/40 | — | — | 34/40 | — |
| independent conv-42 | 14/20 | **15/20** | **15/20** | not run (no DB) | 1,504 |
| frozen six (Phase 13) | **86/120 (71.7%)** | 80/120 (66.7%) | 81/120 (67.5%) | — | 1,619 |
| frozen six ctx / search | 1,619 / 1,092 ms | 1,589 / 1,116 ms | 8,727 / 2,316 ms | — | — |
| dev 60 (conv-41) | 44/60 | — | — | 44/60 | 1,635 |
| dev 60 v8 / v9 | 45/60 / 46/60 | v9 ctx 4,077 | — | — | — |
| Phase-15 dev list 30 | 14/30 v7 | — | — | — | v11 **20/30**, 1.21x |
| Phase-15 dev 48 router | 28/48 v7 | — | — | — | v11 **34/48**, 1.13x |
| Phase-15 synthetic 50 | **19/50 v7** | — | — | — | v11 18/50, gate fail |

- Supermemory matched: pooled 3–1, sign p=0.625; no detectable difference.
- Conv-42: paired v7 vs hybrid 2–3 (p=1.0), vs RAG 1–2 (p=1.0). Hybrid 5/5
  multi-hop; RAG 11/11 temporal; v7 10/11 temporal. **No v7 advantage on the
  third conversation**; compact hybrid is stronger there at 1,522 tokens.
- Frozen six (conv-43/44/47/48/49/50) executed: v7 86/120, hybrid 80/120,
  RAG 81/120 at 5.4x context; paired v7 vs RAG 17–12 (p=0.458).
  Conversation-cluster 95% CI for v7 [62.5%, 82.5%]. No universal win.
- conv-41 dev: v7 44/60, v8 prompt 45/60, v9 coverage 46/60 (p=0.687,
  2.5x context); Supermemory 44/60 (p=1.0). Coverage not adopted.
- Local embeddings on conv-41: 5-11 ms/query vs 1,070 ms remote v7; all-gold@30
  39-41/60; not adopted without reader-level validation.

## Local embeddings (offline, no paid calls)

CPU ONNX bge-base/bge-small/E5-small on the Intel i9:
- end-to-end query 14.6 / 4.8 / 5.6 ms; index 0.08–0.09 ms; remote 3–4 s.
- cold init 0.18–0.47 s; batch 419 turns 5.9–19.5 s; peak RSS 487 MiB.
- all-gold@30 14/20 for all local vs 15/20 remote small; bge-small loses a
  multi-hop question. **Not adopted** without reader-accuracy comparison.
  `phase12/LOCAL_EMBEDDING.md`.

## Corrections / invariants

- Initial-state bug fixed; use `b^T p_0` at exhaustion.
- Backward strict-negative exit needs a nonzero prefix state; zero-state
  counterexample preserved; positive-column/fixed-share safe; exact fallback.
- Fano: `H(Y|M)≤Σh(ε_i)`, `I(X;M)≥H(Y)−Σh(ε_i)`; old reverse inequality false.
- Matrix: `M_iP=aD_iP+1(d_iP)`; operation counts ≠ bit complexity.
- Coding: fixed-length/uniquely decodable; entropy is not a one-shot bit count.
- No novelty/SOTA/Supermemory-win claims. Preserve negative results.

## Budget

| item | USD |
|---|---|
| ledger now (live) | **6.9933** (after dev arms) |
| historical unlogged estimate | +0.1298 |
| reconciled estimate | **7.1231** |
| absolute cap | **19.6995** |
| ledger guard | **19.44** |

Phase-13 spend so far ≈2.42 (frozen 2×6 + RAG + dev 4 arms), all cached; no paid
request is repeated. Details: `phase13/PHASE_13_HANDOFF.md`.

## Remaining

- No further paid runs required for the current claims; dev gains were not
  significant, so no frozen confirmation run is justified.
- Optional future work: targeted list-question coverage arm with more dev
  conversations; local-encoder reader comparison; hosted Supermemory API.
- Do not exceed ledger guard 19.44; do not tune on the frozen six.

## Public repository

https://github.com/momenbuilds/genesis-memory-research (branch `main`, also
`deepseek-phase13`).  Phase-13 arm patch: `phase13/memorybench_patch/`.

## Pointers

`phase13/PHASE_13_HANDOFF.md` · `phase13/PHASE13_FAILURE_ANALYSIS.md` ·
`phase13/dev_protocol.json` · `phase13/COVERAGE_MATH.tex` · `phase13/paper/` ·
`PHASE_12_HANDOFF.md` · `phase12/CLAIMS_REGISTER.md` ·
`phase12/FINAL_MANUSCRIPT_OUTLINE.md` · `phase12/CONV42_BASELINES.md` ·
`phase12/LOCAL_EMBEDDING.md` · `phase12/MULTI_CONVERSATION_PROTOCOL.md` ·
`phase12/compiled/` · `PHASE_11_ERRATA.md` · `NEGATIVE_RESULTS.md`.


## Phase 18 final status (2026-12-17)

**Project complete; no Phase 19.** Final architecture frozen: **Genesis v7**
(compact dense turn retrieval). Final matched all-ten-conversation LoCoMo
sample (200 q, first 20 per conv): v7 **154/200 (77.0%)** vs self-hosted
Supermemory **159/200 (79.5%)**; paired 10 wins / 15 losses / 175 ties, sign
p=0.4244, conversation-cluster bootstrap 95% CI [-5.0, 0.0] pp; v7 uses
1,605 vs 2,636 avg context tokens (-39.1%); verdict: no Genesis superiority.
Arm-C structured extraction rejected (conv-41 dev60 35/60 vs v7 44/60).
Supermemory store verified: 10 namespaces exact mapping (locomo0..9 =
conv-26/30/41/42/43/44/47/48/49/50), 272 docs, 4,856 memories stable 90 s,
contamination repaired. Judge amended pre-final to `deepseek-v4.1-flash-1017`
(BYOK error on unversioned alias). Checkpoint fix: dedupe 869→9.5 MB,
coalescing 100 saves→2 writes, atomic/legacy/crash/error tests pass.
LongMemEval-S sealed, not opened. Final raw ledger **18.7878** + 0.1298 =
**18.9176**; remaining to cap 19.6995 = **0.7819** (raw guard 19.44
remaining 0.6522). Deliverables: `FINAL_RESEARCH_REPORT.md`,
`FINAL_ARCHITECTURE.md`, `FINAL_BENCHMARK_RESULTS.csv`,
`SUPERMEMORY_COMPARISON.md`, `FINAL_COST_ANALYSIS.md`,
`FINAL_SCIENTIFIC_CLAIMS.md`, `genesis_research_paper.pdf`,
`genesis_final_review.zip` (PDF+ZIP copied to `~/Downloads`). 70 offline tests
pass. Public repo https://github.com/momenbuilds/genesis-memory-research.
