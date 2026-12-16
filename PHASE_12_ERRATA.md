# Phase 12 errata (supersedes Phase 11 where they overlap)

1. **Initial-state bug.**  The backward scan ignored a supplied nonuniform
   `initial` at exhaustion and returned `sum(b)`.  Correct test: `b^T p_0`.
   Reproduced counterexample: `log=[(1,1)]`, `votes=(0,1)`, `T=I`,
   `p0=[2,1]`; forward 0, old backward 1, corrected `(0,1)`.  Tests:
   exhaustive, randomized, empty history, zero/nonzero initials
   (`tests/test_certificate_nonnegative.py::TestInitialState`).
2. **Coding theorem.**  A merely injective one-shot code need not have expected
   length ≥ log2|X|; five equiprobable symbols with lengths 1,2,2,3,3 average
   2.2 < log2 5.  The bound needs fixed-length or uniquely decodable/prefix-free
   coding.  Corrected in `VERIFIED_PROOFS.tex` and
   `MEMORY_FORMATION_MATHEMATICS.tex`.
3. **Entropy is not a one-shot bit count.**  Fixed-length storage needs
   `ceil(log2|Y|)` bits; an optimal prefix code has expected length in
   `[H(Y), H(Y)+1)`; block coding approaches H(Y) per symbol asymptotically.
4. **Future usefulness.**  `I(X;Q_future)` is not the useful information.
   Questions can be independent of the history and still require it; the
   primary objective is expected task risk, with `I(Y_Q;M|Q)` or `I(X;M|Q)` as
   task-conditional surrogates.
5. **Bit complexity.**  Bounds include emission magnitudes:
   `L_t=O(log K + t(log(Kr)+log E))`; state `O(KL_t)` bits, dense matrix
   `O(K^2L_t)` bits.  Operation counts remain separate from bit complexity.
6. **Robustness-envelope scope.**  Coupled uncertainty can have exponentially
   many vertices, but independent rectangular boxes have exact two-endpoint
   extrema (Phase-6 audit).  The exponential count is not a lower bound for the
   independent-box model.
7. **Initial-state safe wrapper.**  `decide_transitions` falls back to exact
   forward replay for a zero initial state or a zero-column transition; negative
   initials raise `ValueError`.
8. **No novelty/SOTA claim.**  Standard dense retrieval, compact rendering,
   Fano/data-processing, pointwise dominance and diagonal-plus-rank-one matrix
   calculus are prior art.  The contribution is the audited evaluation and
   boundary corrections.
