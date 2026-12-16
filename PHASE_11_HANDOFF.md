# PHASE_11_HANDOFF — correctness, speed, generalisation, reproducibility

Author: DeepSeek (takeover agent) · branch `deepseek-phase11` (from the
Phase-10 tip) · 2026-12-16

## 0. Budget (absolute cap $5)

| item | USD |
|---|---|
| Phase-10 reconciled end | 4.4743 |
| Phase-11 ledger spend (conv-42 run + tiny failed/aborted attempts) | +0.0606 |
| **ledger now** | **4.4051** |
| historical unlogged MemoryBench estimate (fixed) | +0.1298 |
| **reconciled estimate** | **4.5349** |
| remaining | ≈ **0.4651** |

Guard unchanged: proxy `GENESIS_LEDGER_CAP=4.70`; direct scripts
`GENESIS_BUDGET_USD=4.70` (reconciled ceiling 4.8298 < 5.00).  Services were
stopped after the independent run.  Details: `phase11/ledger_phase11.json`.

## 1. Mathematical corrections (priority 1, 2, 3, 4)

The independent review was right: the old mathematical package contained real
errors.  `PHASE_11_ERRATA.md` is the authoritative list; the main files are
corrected in place.

1. **Fano/chain.**  `I(X;M) >= H(Y|M)` is false.  Correct:
   `H(Y|M) <= sum_i h(eps_i)` and
   `I(X;M) >= I(Y;M) = H(Y)-H(Y|M) >= H(Y)-sum_i h(eps_i)`
   (data processing + chain rule + Fano).  Single balanced query:
   `1-h(eps)`.  Counterexample to the old direction: `M` constant, `Y=X`
   gives `I(X;M)=0 < H(Y|M)`.  Added `tests/test_information_bounds.py`.
2. **Backward certificate.**  For arbitrary nonnegative transitions it is
   false.  Counterexample (K=2, D=I, d=(-1,1), T1=0,
   T2=[[1,1],[0,0]]): forward score 0 (decision 1), backward returns 0 because
   the prefix state is zero while b is strictly negative.  Precise sufficient
   condition: the realised prefix state is nonzero at every strict-negative
   test; positive-column (or positive-row) transitions, including fixed-share,
   suffice.  Added `backward_transitions`, `forward_transitions`,
   `decide_transitions` with an exact fallback, and
   `tests/test_certificate_nonnegative.py`.
3. **Matrix recurrence.**  Correct: `M_i P = a D_i P + 1 (d_i P)`, not
   `d_i (1^T P)`.  Added `compose_recurrence` (O(K^2) per step) and equality
   tests against the dense product.  Operation counts are unit-cost arithmetic,
   not bit complexity: exact integer entries have O(t log(Kr)) bits, so bit
   work and storage are larger.  Corrected in `matrix.py`, phase-4/5/6 notes and
   `MATHEMATICAL_CONTRIBUTIONS.tex`.
4. **Compression / coding / sufficiency / extrema / novelty.**
   - Coding: the entropy lower bound needs fixed-length or uniquely decodable
     codes.  Distinct one-shot codewords of lengths 1,2,2,3,3 average 2.2 <
     log2 5; added as a counterexample.
   - Sufficiency: `p_t` is task-sufficient for sign queries and future updates
     up to positive scale; minimality is not claimed.  The sign pattern of all
     contrasts is a coarser sufficient statistic.  Certificate suffixes are
     task-sufficient under positive transitions; dropping an older prefix is
     justified, arbitrary interior deletion is not.
   - Exact extrema: the independent rectangular multi-edit bound is exact and
     now tested (`rectangular_extrema`); coupled intervals can fail; the
     early-exit envelope returns a sign certificate, not the final numerical
     extrema.  Identity extrema are a standard assignment formulation for the
     stated model, not a new theorem.
   - Novelty: no new mathematical theorem is claimed.  "Ours" labels were
     downgraded to established/applied; priority is not established.

## 2. Latency and indexing (priority 5, offline)

`phase11/latency_index.py` uses only cached vectors; it refuses paid calls.

| provider | dim | stored | cold load | index-only mean/p95 | all-gold@30 | multi-hop MRR |
|---|---|---|---|---|---|---|
| text-embedding-3-small | 1536 | 2.46 MiB | 1.3 ms | 0.11/0.14 ms | 15/20 | 0.292 |
| text-embedding-3-large | 3072 | 4.91 MiB | 6.4 ms | 0.51/1.39 ms | 13/20 | 0.470 |

Matched architecture, different embedding provider: large improves multi-hop
MRR but not all-gold@30 and doubles storage/index cost.  There is no accuracy
case for switching the deployed provider.

The archived v7 **search** is 3–4 s because of the remote embedding call.  The
index is sub-millisecond.  A local embedding provider and persisted turn
vectors are the actionable changes; approximate indexing is unnecessary at 419
turns.  The self-hosted Supermemory local bge search (70–145 ms) is a different
store, shown only as a local-embedding reference.  The MemoryBench `genesis7`
provider now has a persistent SHA-256-keyed embedding cache (batch 16), which
also made the failed conv-42 retry possible.

## 3. The two reserved multi-hop failures (priority 6)

`phase11/FAILURES_CONV30.md` (development examples only):

- q4 (gold: fair, networking, dance competition): Genesis retrieves fair and
  networking but not the dance-competition turn; Supermemory retrieves two
  dance-competition memories but its reader omits them.  The annotated evidence
  list points at `D8:4` (Gina's store), not `D8:13` (the competition).  It is
  a retrieval + reader + annotation issue, not a clean architecture verdict.
- q11 (gold: six months): both answer five months.  Genesis retrieves only
  June/July opening turns; Supermemory has February and June but not the 20
  January job-loss turn.  The calendar interval is five months, so the label is
  ambiguous.  No tuning or prompt change follows.

## 4. Independent conversation-level split (priority 7)

Precommitted `phase11/indep_split_manifest.json`: conv-42 q0-19, untouched by
the Phase-7 pilot and Phase-9/10 dev/reserved sets.  Successful run
`mb-p11-indep-conv42b`.

- Genesis v7: **14/20 = 0.70**, Wilson [0.48, 0.86]; temporal 10/11,
  multi-hop 3/5, open-domain 1/4; 1,504 ctx tokens; 1.07 s mean search.
- Dev/reserved: 18/20 (0.90, Wilson [0.70, 0.97]); pooled 36/40.
- Fisher 14/20 vs 18/20 p=0.235; vs pooled p=0.070.  Not significant at n=20.
- No matched baseline completed: a RAG attempt was aborted before any
  reader/judge result; it is preserved as a log and not used.  The first v7
  attempt failed on an embedding timeout; its checkpoint/log are preserved.
- Reading: **0.90 on conv-26/30 and 0.70 on conv-42**; conversation-level
  generalisation is not uniform and is not established.  Do not claim SOTA.

## 5. Reproducibility (priority 8)

- `phase10/analyze_matched.py` now reads archived
  `phase10/memorybench/runs/*/report_summary.json` first and falls back to the
  external sibling only if present.  `GENESIS_MB_RUNS=/nonexistent python3 -B
  phase10/analyze_matched.py` reproduces 18/16, 18/18, 36/34, p=0.625.
- `phase11/verify_offline.py` checks those numbers and the q4/q11 audit with no
  network.
- 31 Python tests pass (`python3 -B -m unittest discover -s tests`).
- Archive contains Phase-10/11 report summaries, provider source, manifests,
  logs, latency JSON/MD, independent-split JSON/MD and corrected TeX.

## 6. Files (Phase 11)

`PHASE_11_HANDOFF.md`, `PHASE_11_ERRATA.md`, `PROJECT_STATE.md`,
`VERIFIED_PROOFS.tex`, `MEMORY_FORMATION_MATHEMATICS.tex`,
`MATHEMATICAL_CONTRIBUTIONS.tex`, `NEGATIVE_RESULTS.md`,
`phase11/LATENCY.md`, `phase11/latency_index.{py,json}`,
`phase11/FAILURES_CONV30.md`, `phase11/analyze_failures.{py,json}`,
`phase11/INDEPENDENT_SPLIT.md`, `phase11/indep_split_result.json`,
`phase11/indep_split_manifest.json`, `phase11/locomo_indep_conv42.json`,
`phase11/run_indep_conv42b.log`, failed/aborted logs,
`phase11/memorybench/` (provider + run summary + README),
`phase11/ledger_phase11.json`, `phase11/verify_offline.py`.
New tests: `tests/test_certificate_nonnegative.py`,
`tests/test_exact_extrema.py`, `tests/test_information_bounds.py`; matrix
recurrence test added to `tests/test_matrix.py`.

## 7. Honest status / next work

- Correctness improved; no new theorem and no superiority claim.
- v7 is strong on two conversations and 0.70 on a third; n is small.
- Latency bottleneck identified (remote embeddings), not re-architected.
- Remaining budget ≈ $0.47; a multi-conversation split with a matched baseline
  is the defensible next evaluation but is not started here.
