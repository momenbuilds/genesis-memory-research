# Negative results register (preserved across all phases)

| # | Phase | Negative result | Evidence |
|---|---|---|---|
| 1 | 1 | Posterior probability is a better correctness signal than worst-case robustness (certification depth): concordance 0.76–0.90 (conf) vs 0.47–0.65 (depth), confounded with cold start | `results/raw/margin.jsonl` |
| 2 | 1/6 | Coupled full robustness envelope can have ~2^{Kt} vertices; independent rectangular boxes have exact two-endpoint extrema, so this is not an exponential lower bound for the independent-box model | Phase 1 counts; `mathematics/phase6_audit.tex` |
| 3 | 2 | Minimality (shortest suffix) fails for the paired alphabet: rectangular min 5 vs paired 4 | `mathematics_review` counterexample; `tests/test_bounds.py` |
| 4 | 2 | Naive triangle bound with fixed-point influences is unsound in general (multi-affine cross terms) | `src/context/robust.py` `naive_triangle` rejected |
| 5 | 2 | Lazy edit policy pays up to 3n−1 reads (not 2n) | Phase 2 protocol 06 |
| 6 | 2 | Batch majority shortcut fails adoption (certifies < needed, speedup criterion missed) | protocol 07 |
| 7 | 2 | Affine/interval/influence bounds certify 0% for multi-edit at K=8 (m≥2) | `results/raw/editcert.jsonl` |
| 8 | 2 | Consolidation droppability is workload-relative; shrinks with query diversity (91→86% at 64 queries drift) | `results/raw/consolidate.jsonl` |
| 9 | 2 | No sublinear incremental update for the O(K) point state (refined: O(K²) matrix state + segment tree gives log-time matvec query only) | Phase 4 matrix analysis |
| 10 | 2 | 82% of decisions certifiable? no: certificate-gated adaptive context = 1.0000 agreement but accuracy ceiling = filter accuracy | protocol 12 |
| 11 | 4 | LongMemEval held-out: no system beats hybrid retrieval; adaptive expansion/confidence gating not better than plain hybrid | `results/raw/lmeval_heldout*.jsonl` |
| 12 | 5 | Confirmation: CoT prompt effect (95.0%) is not a Genesis contribution; certificate system (0.85) below hybrid (0.867) | p5conf |
| 13 | 5 | Confidence-gated stopping reduces accuracy (0.74 vs 0.867); INSUFFICIENT signal rarely fires / weak | p5dev/p5conf |
| 14 | 5 | Turn-level retrieval underperforms session hybrid on LongMemEval (0.775 vs 0.90) | p5dev |
| 15 | 5 | More context (hybrid_20) hurts (0.825 < 0.90) | p5dev |
| 16 | 5 | Paid reader (deepseek-v4.1-flash) not better than free uncensored model (0.85 vs 0.90) | p5dev |
| 17 | 6 | Adaptive interaction bonuses: zero net correct vs ablation, +37% input tokens | `phase6/HANDOFF` |
| 18 | 7 | Executable memory checks (coding study) add nothing over a strong revision-aware decision file: identical 93.62%, 0/0/32 | `phase7/coding/results/raw.jsonl` |
| 19 | 7 | Typed "conditional" execution on temporal QA: 6/18; fallback=route-to-turn | `phase7/qa_*.json` |
| 20 | 7 | Supermemory mid-extraction measurement (12/18) was a confound: partial memory agents → corrected to 18/18 | `phase7/sm_qa_partial/` |
| 21 | 8 | v6 coverage-aware selection + neighbours + chronological: no accuracy or token gain over compact-only | `mb-genesis6-20` vs `mb-genesis-c-20` |
| 22 | 8 | Multi-hop failures are NOT reasoning-limited: gold-evidence oracle 8/8; gold-turn recall only 5/17 (29%) in returned 30 | `phase9/reason_diag.jsonl` |
| 23 | 8/9 | Two-pass extraction (12/20) and evidence ledger (14/20) do not beat full context (13/20 dev); ledger adds calls | `phase9/reason_diag.jsonl` |
| 24 | 9 | BM25 in turn-level hybrid hurts recall vs pure dense (multi-hop rec@30 0.35 vs 0.65) — the 0.5/0.5 hybrid was the culprit | `phase9/recall_probe.py` |
| 25 | 9 | Supermemory entity loss: 38% mid-sentence proper-noun coverage; literal gold answer in 3/18 memories; no provenance pointers | `phase8/sm_memories.json` |
| 26 | 9 | Original identity held-out seed unrecoverable (only sha256 committed) — blocked; replaced by fresh v2 protocol | `phase7/seed.sha256`, `phase8/seed_v2.*` |
| 27 | 9 | Accounting gap: MemoryBench `/responses` calls were forwarded but not logged; estimated $0.130 unlogged; guard added | `phase8/ledger_phase8.json` |

| 28 | 11 | Old Fano display `I(X;M) >= H(Y|M)` is false (M constant, Y=X gives 0 >= H(X)); corrected to `H(Y|M) <= sum h(eps_i)` and `I(X;M) >= H(Y)-sum h(eps_i)` | `tests/test_information_bounds.py` |
| 29 | 11 | Backward certificate fails for arbitrary nonnegative transitions with a zero prefix state (T1=0, T2=[[1,1],[0,0]], d=(-1,1): forward 1, backward 0); nonzero-prefix/positive-column assumption added; safe fallback | `tests/test_certificate_nonnegative.py` |
| 30 | 11 | "Any injective code length >= H(X)" fails for one-shot non-prefix codewords (lengths 1,2,2,3,3: avg 2.2 < log2 5); coding assumption corrected | `tests/test_information_bounds.py` |
| 31 | 11 | Matrix recurrence `d_i(1^T P)` was wrong; correct `1(d_i P)`; operation counts are not bit complexity (integer bits grow with t) | `tests/test_matrix.py` |
| 32 | 11 | Genesis v7 independent conv-42 split: 14/20 (0.70), below the 18/20 dev/reserved; Fisher vs 18/20 p=0.235 (n.s.), no matched baseline; do not claim uniform conversation-level generalisation | `phase11/INDEPENDENT_SPLIT.md` |
| 33 | 11 | Reserved q4: Genesis did not retrieve the dance-competition turn; Supermemory retrieved it but its reader omitted it; q11: both miss the January start and gold says six months vs five calendar months (label ambiguity) | `phase11/FAILURES_CONV30.md` |
| 34 | 11/12 | First conv-42 ingest failed on an embedding timeout; the Phase-11 RAG attempt was aborted. Phase 12 later completed RAG (15/20); the aborted attempt is preserved but not used as evidence | `phase11/run_indep_conv42*.log`, `phase12/CONV42_BASELINES.md` |

| 35 | 12 | `decide_transitions` ignored a nonuniform initial state at exhaustion (returned `sum(b)`); reproducible counterexample fixed with `b^T p_0`, exhaustive/randomized tests and empty-history tests | `tests/test_certificate_nonnegative.py::TestInitialState` |
| 36 | 12 | Independent conv-42: v7 14/20, compact hybrid 15/20, standard RAG 15/20; paired p=1.0. No v7 advantage; hybrid 5/5 multi-hop, RAG 11/11 temporal | `phase12/CONV42_BASELINES.md`, `phase12/conv42_baselines.json` |
| 37 | 12 | Local CPU embeddings (bge-base/bge-small/E5-small) cut query latency to 4.8–14.6 ms but lose at least one all-gold@30 question (14 vs 15); bge-small loses a multi-hop question. Not adopted without reader accuracy | `phase12/LOCAL_EMBEDDING.md`, `phase12/local_embedding.json` |
| 38 | 12 | Full multi-conversation protocol (6 conv × 20 q × 2 systems) projects ≈$0.72, above the remaining $0.1303 guard; not executed. No underpowered substitute run | `phase12/MULTI_CONVERSATION_PROTOCOL.md` |
| 39 | 12 | "One-shot injective code ≥ log2|X|" corrected: false for non-prefix distinct codewords; entropy is expected/asymptotic, not a literal one-shot bit count | `VERIFIED_PROOFS.tex`, `tests/test_information_bounds.py` |
| 40 | 12 | `I(X;Q_future)` is not the useful-information objective; questions can be history-independent and still require memory. Use expected task risk / task-conditional information | `MEMORY_FORMATION_MATHEMATICS.tex` |
