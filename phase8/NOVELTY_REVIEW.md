# Novelty review (Phase 8) — what is ours vs established
> **Phase 12 note.** The exponential-envelope statement is scoped to coupled
> uncertainty; independent rectangular boxes have exact two-endpoint extrema.
> No priority/novelty claim is established.

Reviewed against the literature gathered in Phases 1–5 (same-decision
probability; imprecise HMM backward inference; zonotope/affine abstract
interpretation; fixed-share tracking; decision-theoretic memory value; cascaded
retrieval; adaptive early exit) and the Phase-8 Supermemory/MemoryBench audit.

## Established (not ours)
- Fixed-share / exponentially weighted mixtures for tracking experts
  (Herbster–Warmuth; Robinson–Herbster 2021).
- Same-decision probability as stopping/selection criterion (Chen, Choi,
  Darwiche, JAIR 2014, DOI 10.1613/jair.4218).
- Backward sign/dominance inference in imprecise HMMs / POMDPs (De Bock 2017;
  de Cooman 2012; Sanner 2010).
- Affine/zonotope abstract interpretation for certified bounds (Singh et al.
  NeurIPS 2018; Mirman et al. ICML 2018).
- Decision-theoretic value of memory, recovery costs, pointers (Lin et al.
  arXiv:2610.31303); cascaded/indexical retrieval and early exit (RAEE ICLR
  2026; BalanceRAG; MiCP; EDAR); LongMemEval (Wu et al. ICLR 2025,
  arXiv:2410.10813).
- Turn-level / session decomposition (LongMemEval's own indexing stage).
- MemoryBench and Supermemory local (MIT SDK/framework; self-hosted binary
  under lite licence).

## Ours (defensible, small)
1. **Exact single-edit influence identity for the fixed-share filter**:
   the score is exactly linear in each emission,
   $s(e_j)=\sum_k c_{j,k}a_{j-1,k}e_{j,k}$ (because each emission appears once),
   giving an exact O(K) edit-robustness certificate. Verified exhaustively.
   (Reverse-mode structure applied to this filter; the linearity is elementary
   — the contribution is the explicit certificate identity.)
2. **Certificate-validity characterisation for adaptive transitions**:
   exact for a precomputable nonnegative schedule under the Phase-11
   nonzero-prefix condition (zero-state transitions break it); breaks for
   causal-past evidence-dependent transitions (explicit counterexample); edit-invalidation; family-robust sign test; hierarchical
   block-skip bound; non-composability of per-query certificates vs the task-sufficient
   filter state (minimality not claimed).
3. **Sound scalable approximations and an explicit rejected bound**: interval,
   affine (zonotope), symmetric influence bound; the naive triangle bound is
   rejected as unsound in general (multi-affine cross-terms). Negative result:
   minimality of the certificate fails for the paired alphabet; the full
   robustness envelope is exponential (~2^{Kt} vertices).
4. **Empirical diagnostics**: matched-condition LongMemEval-S comparisons
   (turn-level retrieval matches full/hybrid accuracy at ~87% fewer reader
   tokens; CoT-prompt hybrid 95.0% on a 50-question confirmatory set);
   the failure taxonomy (retrieval saturates, errors concentrate on multi-
   answer-session aggregation); the Supermemory extraction-quality analysis;
   MemoryBench genesis vs rag (70% vs 50%, 20 q) and v6 compact context
   (74% fewer tokens at equal accuracy).
5. **Negative empirical results**: executable memory checks add nothing over a
   strong revision-aware decision file; adaptive interaction bonuses, adaptive
   expansion, confidence-gated stopping do not help; adaptive transitions'
   causal-past certificate break.

## Not claimed
Priority for the stopping rule (SDP/dominance predates it); any leaderboard
superiority; beating Supermemory (tie on 18 pilot questions; small-sample
comparisons only); an end-to-end guarantee from certificates to LLM answers.
