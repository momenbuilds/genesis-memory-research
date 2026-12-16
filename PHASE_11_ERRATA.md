# Phase 11 errata — corrections to earlier mathematical claims

This file is the authoritative list of corrections.  The corrected proofs are
in `VERIFIED_PROOFS.tex` and `MEMORY_FORMATION_MATHEMATICS.tex`; regression
tests are in `tests/test_certificate_nonnegative.py`, `tests/test_matrix.py`,
`tests/test_exact_extrema.py` and `tests/test_information_bounds.py`.

1. **Fano/chain bound.**  The display `I(X;M) >= H(Y|M)` (and the following
   `H(Y|M) >= sum(...)`) was wrong.  Correct:
   `H(Y|M) <= sum_i h(eps_i)` and
   `I(X;M) >= I(Y;M) = H(Y)-H(Y|M) >= H(Y)-sum_i h(eps_i)`
   (data processing + chain rule + Fano).  Counterexample to the old claim:
   `M` constant, `Y=X`, so `I(X;M)=0 < H(Y|M)`.
2. **Backward certificate for arbitrary nonnegative transitions.**  False with a
   zero prefix state.  Counterexample (K=2, D=I, d=(-1,1), T1=0,
   T2=[[1,1],[0,0]]) gives forward score 0 (decision 1) and backward 0.  The
   strict-negative exit is valid only when the realised prefix state is nonzero
   at each test; positive-column (or positive-row) transitions, including
   fixed-share, suffice.  A safe wrapper falls back to exact forward replay.
3. **Matrix recurrence.**  Correct: `M_i P = a D_i P + 1 (d_i P)`, not
   `d_i (1^T P)`.  The `O(K^2 t)` and related counts are unit-cost arithmetic
   operations; exact integer bit lengths grow as `O(t log(Kr))`, so they are not
   bit-complexity or wall-clock bounds.
4. **Coding assumption.**  "Any injective code has expected length >= H(X)" is
   false for one-shot non-prefix codewords.  Five equiprobable symbols with
   lengths 1,2,2,3,3 average 2.2 < log2 5.  The entropy bound needs fixed-length
   or uniquely decodable/prefix-free encoding.
5. **Sufficient-statistic language.**  `p_t` is task-sufficient for sign
   queries and future updates (up to positive scale), but minimality is not
   claimed.  The sign pattern of all contrasts is a coarser sufficient
   statistic.  "Exact sufficient statistic" for the certificate union is
   replaced by "task-sufficient under the positive-transition caveat".
6. **Droppable rows.**  The union of per-query suffixes is a suffix; dropping an
   older prefix is justified under positive transitions.  Deleting interior
   rows, changing the number of transitions, or zero-state transitions is not
   covered.  The 75–93% figure is a measured corpus result, not a universal
   deletion theorem.
7. **Exact extrema.**  The independent rectangular multi-edit bound is exact for
   fixed transitions and independent per-entry intervals (now tested in
   `rectangular_extrema`).  Coupled intervals (paired alphabet) can make it only
   a bound.  The early-exit envelope returns a sign certificate, not the
   numerical extrema of the final score.
8. **Identity extrema.**  Exact assignment result is model-specific: fixed
   candidate sets, distinct identities, additive value in the selected subset.
   It is a standard assignment formulation, not a new theorem.
9. **Novelty.**  No new mathematical theorem is claimed.  Earlier "Ours" labels
   are downgraded to established/applied unless a negative result is claimed.
