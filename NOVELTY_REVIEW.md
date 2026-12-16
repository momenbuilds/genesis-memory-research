# Novelty review (consolidated, Phases 1–11)

## Established prior work (not ours)
- Fixed-share / exponentially weighted mixtures for tracking experts
  (Herbster–Warmuth; Robinson–Herbster, NeurIPS 2021).
- Same-decision probability: stopping & selection criterion
  (Chen, Choi, Darwiche, JAIR 2014, DOI 10.1613/jair.4218; Choi–Xue–Darwiche
  IJCAI 2013).
- Backward sign/dominance inference in imprecise HMMs / POMDPs (De Bock 2017;
  de Cooman 2012; Sanner 2010).
- Affine / zonotope abstract interpretation (Singh et al. NeurIPS 2018;
  Mirman et al. ICML 2018).
- Decision-theoretic memory value, recovery cost, pointers (Lin et al.
  arXiv:2610.31303); cascaded retrieval / early exit (RAEE ICLR 2026,
  BalanceRAG, MiCP, EDAR); value of information and adaptive computation.
- LongMemEval (Wu et al. ICLR 2025, arXiv:2410.10813), LoCoMo, MemoryBench,
  Supermemory local.
- Turn/session decomposition, compact context, question decomposition,
  hierarchical extraction, evidence ledgers: standard patterns; no novelty
  claimed for the mechanisms themselves.

## Our defensible contributions (small; explicit — no priority claimed)

**Phase 11 audit.** No new mathematical theorem is claimed.  The backward
certificate is established pointwise-dominance inference; single-edit
linearity, diagonal-plus-rank-one composition, Fano/chain bounds and assignment
extrema are standard or elementary.  The audited contributions are boundary
cases, negative results, the corrected recurrence/complexity separation and the
matched empirical comparisons.  Do not cite ``novelty'' or priority from this
file without the audit in `PHASE_11_ERRATA.md`.
1. **Exact single-edit influence identity** for the fixed-share filter:
   score is exactly linear in each emission,
   $s(e_j)=\sum_k c_{j,k}a_{j-1,k}e_{j,k}$, hence an exact O(K) edit-robustness
   certificate; verified exhaustively. Elementary proof (each emission appears
   once) but not previously written for this filter; application-level.
2. **Certificate validity characterisation:** exact for a precomputable
   nonnegative transition schedule (time gaps) under the Phase-11
   nonzero-prefix condition (arbitrary zero-state transitions break it); breaks for
   causal-past evidence-dependent schedules (explicit counterexample);
   edit invalidation; family-robust endpoint test; hierarchical block-skip
   bound; per-query suffix is non-composable vs the task-sufficient filter
   state (minimality not claimed).
3. **Sound scalable bounds + rejection:** interval, affine/zonotope, symmetric
   influence bound; proof that naive fixed-point triangle bound is unsound in
   general; minimality of the suffix fails for the paired alphabet; full
   coupled robustness envelope can be exponential; independent boxes have exact
extrema. Complexity correction: diagonal+rank-one
   step matrix, correct composition, O(K²t) sequential arithmetic operations
   (bit complexity is larger), segment tree O(K³t) build / O(K² log t) matvec
   query.
4. **Memory-formation theory (elementary):** impossibility of universal
   lossless question compression ($\log|X|$ bits); finite query-family answer
   vector task-sufficiency + the corrected Fano/chain lower bound;
   certificate-suffix union task-sufficiency (positive-transition caveat);
   rate-distortion hierarchy; recoverable compression.  None of this is claimed
   as new mathematics, and the coding assumption is stated.
5. **Empirical diagnostics:** matched-condition LongMemEval-S comparisons;
   turn-level retrieval matching full/hybrid at ~87% fewer reader tokens;
   CoT+hybrid 95.0% on a fresh confirmatory set; multi-answer-session failure
   taxonomy; a quantified extraction-quality analysis of self-hosted
   Supermemory (1,221 memories); turn-level gold-recall diagnosis; formatting
   vs selection ablation (all token win = formatting); dense-only turn
   retrieval (v7) improving multi-hop 3/8→7/8 dev, 2/6→4/6 reserved.
6. **Negative results:** executable memory checks = decision file; adaptive
   bonuses / expansion / confidence gating / certificate-gated stopping /
   v6 selection do not help.

## Not claimed
Priority for the stopping rule; any leaderboard or Supermemory-superiority
claim; an end-to-end certificate→LLM guarantee; novelty of turn-level
retrieval, compact context, evidence ledgers, decomposition, or hierarchical
extraction.
