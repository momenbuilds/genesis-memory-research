# Final scientific claims register (Phases 1–12)

Status: **Established** (standard result applied), **Applied** (explicit
derivation/engineering, not new mathematics), **Empirical** (measured here),
**Negative** (refuted/limits), **Unverified** (not established; do not cite as
fact).  Every row names a proof, code test or archived record.

| # | Claim | Status | Evidence / scope |
|---|---|---|---|
| 1 | Backward sign/dominance scan returns the forward decision for fixed-share and for nonnegative transitions whose realised prefix state is nonzero (positive-column/positive-row conditions suffice). | Established + Applied | `VERIFIED_PROOFS.tex` Prop. 1; `tests/test_filter.py`, `tests/test_certificate_nonnegative.py`. Scope: exact arithmetic, nonnegative states. |
| 2 | Arbitrary nonnegative transitions with a zero prefix state can break the strict-negative exit; counterexample T1=0, T2=[[1,1],[0,0]], d=(-1,1) gives forward 1, backward 0. | Negative | `VERIFIED_PROOFS.tex` counterexample; regression test. |
| 3 | The backward exhaustion test must use the inner product with the initial state, not `sum(b)`; nonuniform initial states and empty histories are covered. | Applied (bug fix) | `src/context/certificate.py`; `tests/test_certificate_nonnegative.py::TestInitialState`. |
| 4 | Single-edit influence is exactly linear in each emission, `s(e_j)=Σ_k c_{j,k}a_{j-1,k}e_{j,k}`. | Established/Applied (multilinearity) | `tests/test_influence.py`; not claimed novel. |
| 5 | `M_i=aD_i+1d_i^T`; correct composition `M_iP=aD_iP+1(d_iP)`; operation counts `O(K^2t)`, `O(K^3t)`, `O(K^2 log t)` are arithmetic, not bit complexity. | Applied | `src/context/matrix.py`; `tests/test_matrix.py::test_composition_recurrence_matches_matmul`; bit length includes emission magnitudes E. |
| 6 | For independent rectangular boxes the multi-edit extrema are exact (two backward endpoint vectors); coupled intervals can fail; the early envelope exit is a sign certificate, not the final numerical extremum. | Applied | `src/context/bounded.py::rectangular_extrema`; `tests/test_exact_extrema.py`; paired-alphabet negative. |
| 7 | For a finite query family, `H(Y|M)≤Σ h(ε_i)` and `I(X;M)≥I(Y;M)≥H(Y)−Σ h(ε_i)` (data processing + chain rule + Fano, marginal errors via Jensen). | Established (Fano/data processing) | `VERIFIED_PROOFS.tex`; `MEMORY_FORMATION_MATHEMATICS.tex`; `tests/test_information_bounds.py`. |
| 8 | The old display `I(X;M)≥H(Y|M)` is false (constant M, Y=X). | Negative | Corrected proofs; test. |
| 9 | `p_t` is task-sufficient for sign queries and future updates up to positive scale; minimality is not claimed; the sign pattern of all contrasts is coarser. | Applied | `VERIFIED_PROOFS.tex`; `MEMORY_FORMATION_MATHEMATICS.tex`. |
| 10 | Per-query certificate suffixes are not composable across queries/future updates; the union of suffixes is task-sufficient under positive transitions; dropping an older prefix is justified, arbitrary interior deletion is not. | Applied + Negative | Phase-5 counterexample; union argument; Phase-11/12 corrections. |
| 11 | Universal lossless question compression needs injectivity; the entropy bound requires fixed-length or uniquely decodable coding. One-shot non-prefix distinct codewords can beat `log2|X|` (lengths 1,2,2,3,3). | Established + Negative | `VERIFIED_PROOFS.tex` coding remark; `tests/test_information_bounds.py`. |
| 12 | `H(Y)` is an expected/asymptotic rate, not a literal one-shot bit count; fixed-length needs `ceil(log2|Y|)`, prefix expected length is in `[H,H+1)`, block coding approaches H. | Established | Corrected coding remark/theorem. |
| 13 | Future-task usefulness is **not** `I(X;Q_future)`; questions can be independent of history yet require it. The primary objective is expected task risk; `I(Y_Q;M|Q)` or `I(X;M|Q)` are surrogates. | Established critique + Applied | `MEMORY_FORMATION_MATHEMATICS.tex` expected-usefulness section. |
| 14 | Identity possible-world extrema are exact assignment costs for the stated model (fixed candidate sets, distinct identities, additive value). | Established (assignment problem) | `phase7/assignment.py`; `tests/test_exact_extrema.py`; model-specific. |
| 15 | Matched MemoryBench LoCoMo dev+reserved: Genesis v7 36/40 vs self-hosted Supermemory 34/40; paired 3–1, exact sign p=0.625; reserved 18/20 both with identical misses. | Empirical | `phase10/MATCHED_SUPERMEMORY.md`; `phase10/matched_results.json`; no detectable difference, no superiority claim. |
| 16 | Dev/reserved v7 18/20 vs compact hybrid 14/20 (dev p=0.125; reserved p=0.5); dev was used to select dense-only, so this is suggestive, not confirmatory. | Empirical | `FINAL_ARCHITECTURE.md`; `MASTER_EXPERIMENT_RESULTS.csv`. |
| 17 | Independent conv-42 (precommitted q0–19): v7 14/20, compact hybrid 15/20, standard RAG 15/20; paired differences p=1.0; no v7 advantage; hybrid covers 5/5 multi-hop, RAG 11/11 temporal, dense 10/11 temporal. | Empirical + Negative | `phase12/CONV42_BASELINES.md`; `phase12/conv42_baselines.json`; reports `mb-p11-indep-conv42b`, `mb-p12-conv42-hybrid`, `mb-p12-conv42-rag`. |
| 18 | Conversation-level generalisation is not uniform: 18/20 on conv-26/30 vs 14/20 on conv-42; broader multi-conversation generalisation is **unverified**. | Empirical + Unverified | Phase-11/12 records; frozen protocol only, not executed (`phase12/MULTI_CONVERSATION_PROTOCOL.md`). |
| 19 | Local CPU embeddings (bge-base/bge-small/E5-small) reduce end-to-end retrieval query latency from 3–4 s remote to 4.8–14.6 ms; index-only is 0.08–0.09 ms; all-gold@30 drops from 15/20 (remote small) to 14/20, and bge-small drops one multi-hop question. | Empirical | `phase12/LOCAL_EMBEDDING.md`; `phase12/local_embedding.json`. Not adopted without a paid reader accuracy comparison. |
| 20 | Persistent embeddings/cache make ingestion repeatable and avoid re-embedding; local batch ingestion is 5.9–19.5 s/419 turns, cold init 0.18–0.47 s, peak RSS 487 MiB. | Empirical | `phase12/local_embedding.json`; Phase-12 provider cache. |
| 21 | The two reserved multi-hop failures are retrieval/reader/annotation issues: q4 evidence list points at D8:4 (Gina) while the gold answer uses D8:13 (dance competition); q11 gold says six months while Jan 20→Jun 20 is five and both systems answer five. | Negative / development examples | `phase11/FAILURES_CONV30.md`; `phase11/failure_analysis.json`. No tuning. |
| 22 | Standard dense retrieval, compact rendering, Fano's inequality, pointwise-dominance certificates, and diagonal-plus-rank-one matrix calculus are **not** claimed as novel inventions. | Negative/position | `PHASE_11_ERRATA.md`; `MATHEMATICAL_CONTRIBUTIONS.tex` novelty audit; `NOVELTY_REVIEW.md`. |
| 23 | Any claim of SOTA, beating Supermemory, universal conversation-level generalisation, or new mathematical priority is **not supported**. | Unverified/negative | This register; Phase-10/12 results. |

## Strongest defensible contribution

A **matched-condition, audited evaluation of compact turn-level memory** that
(a) ties the actual self-hosted Supermemory on 40 questions, (b) shows the v7
dense-only 90% is conversation-dependent (14/20 on a precommitted third
conversation, below compact hybrid/RAG at 15/20), (c) supplies correct
boundary mathematics (zero-state certificate, coding/Fano, matrix/bit
complexity), and (d) records the negative results and reproducible artifacts.
The contribution is scientific discipline and evidence, not a new retrieval or
memory mechanism.
