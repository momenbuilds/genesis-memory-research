# Final manuscript outline (Phases 1–12)

Every empirical claim points to an archived record; every mathematical claim
points to a proof or test.  Standard retrieval, compact formatting, Fano and
matrix calculus are prior art, not contributions.

1. **Introduction**
   - Memory as a decision/task problem; what “decision equivalence” does and
     does not mean.
   - Contributions: audited compact-memory evaluation, matched Supermemory tie,
     conversation-level variance, boundary mathematics, negative results.
   - Explicit non-claims: SOTA, beating Supermemory, new theorem, universal
     generalisation.  (`phase12/CLAIMS_REGISTER.md` rows 22–23.)

2. **Background and prior art**
   - Fixed-share/EWA tracking; pointwise dominance/imprecise HMM; same-decision
     probability; Fano/source coding; assignment problems; turn/session
     retrieval, compact context, RAG, Supermemory.
   - No novelty claimed for these.

3. **Systems and matched protocol**
   - Genesis v7: dense-only turn index, compact `[date] speaker: text`, unchanged
     reader (`FINAL_ARCHITECTURE.md`).
   - Baselines: compact hybrid, standard RAG, self-hosted Supermemory where the
     existing DB covers the conversation.
   - Same reader/judge/prompt/searchLimit; accounting proxy and caches.

4. **Certificate and matrix theory (corrected)**
   - Backward sign certificate; nonzero-prefix condition; zero-state
     counterexample; safe fallback; initial-state inner product
     (`VERIFIED_PROOFS.tex`; `tests/test_certificate_nonnegative.py`).
   - Single-edit influence; multi-edit exact rectangular extrema and coupled
     counterexample; matrix recurrence and arithmetic-vs-bit complexity
     (`tests/test_matrix.py`, `tests/test_exact_extrema.py`).

5. **Memory-formation information theory (corrected)**
   - No universal lossless question compressor; coding regimes (fixed-length,
     prefix expected length, asymptotic block coding).
   - Correct Fano/data-processing bound; marginal-error Jensen step.
   - Task sufficiency vs minimality; certificate suffix union; future-task risk
     is not `I(X;Q_future)` (`MEMORY_FORMATION_MATHEMATICS.tex`).

6. **LongMemEval-S**
   - Dev/held-out/confirmatory results; turn-level vs hybrid; CoT prompt effect
     (not a Genesis contribution).
   - Negative results: adaptive gating, more context, paid reader.

7. **LoCoMo dev/reserved and Supermemory**
   - v7 18/20 dev, 18/20 reserved, 36/40; matched Supermemory 34/40; paired
     3–1 p=0.625; no detectable difference (`phase10/`).
   - Formatting vs selection ablation; dense-only retrieval diagnosis.

8. **Independent conv-42 and baselines**
   - v7 14/20, compact hybrid 15/20, RAG 15/20; paired p=1.0; hybrid 5/5
     multi-hop, RAG 11/11 temporal; no v7 advantage
     (`phase12/CONV42_BASELINES.md`).
   - Harder conversation + architecture-dependent trade-offs; one conversation,
     not generalisation.

9. **Local embedding study**
   - CPU ONNX bge-base/bge-small/E5-small: 4.8–14.6 ms end-to-end vs 3–4 s
     remote; index sub-ms; cold init/batch/RSS; all-gold 14 vs 15; not adopted
     without reader accuracy (`phase12/LOCAL_EMBEDDING.md`).

10. **Failures and negative results**
    - Multi-hop q4/q11 as retrieval/reader/annotation examples
      (`phase11/FAILURES_CONV30.md`).
    - Register: `NEGATIVE_RESULTS.md`; no tuning on held-out data.

11. **Limitations and unverified hypotheses**
    - n=20/40, one reader/judge, conversation variance; multi-conversation
      protocol frozen but **not executed** (`phase12/MULTI_CONVERSATION_PROTOCOL.md`).
    - Local accuracy trade-off not measured with a reader.
    - No end-to-end certificate→LLM guarantee.

12. **Reproducibility**
    - Offline checks (`phase11/verify_offline.py`, `phase12/verify_offline.py`, 35 tests;
      local embedding command), archive paths, caches excluded, budget
      ledger (`phase12/ledger_phase12.json`).
