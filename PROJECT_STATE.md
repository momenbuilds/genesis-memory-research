# PROJECT_STATE — Genesis (updated 2026-12-16, Phase 17)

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

## Prior milestone## Prior milestone## Prior milestone## Prior milestone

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
