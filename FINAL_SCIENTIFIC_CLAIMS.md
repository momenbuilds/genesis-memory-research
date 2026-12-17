# Final scientific claims register

Status legend: **verified** (evidence recorded), **verified negative**
(tested and not supported), **withdrawn/invalid** (superseded), **forbidden**
(must not be claimed).

| id | claim | evidence | status |
|---|---|---|---|
| F1 | On the final matched all-ten LoCoMo sample (200 questions, first 20 per conversation), Genesis v7 scores 154/200 (77.0%) and self-hosted Supermemory 159/200 (79.5%) | `phase18/results/final_results.json`, `FINAL_BENCHMARK_RESULTS.csv`; runs `mb-p18-all20-*` | **verified** |
| F2 | Genesis v7 beats Supermemory | paired 10 wins/15 losses/175 ties; exact sign p=0.4244; conversation-cluster bootstrap 95% CI [-5.0, 0.0] pp | **verified negative / forbidden** |
| F3 | Genesis v7 uses fewer context tokens than Supermemory | 1,605 vs 2,636 avg tokens/question (−39.1%) | **verified** |
| F4 | Supermemory query search is faster here (local bge vs remote dense) | mean 874 ms vs 1,786 ms | **verified** |
| F5 | Supermemory ingestion is expensive relative to v7's extraction-free index | LEDGER window $7.9272 for new 203 docs vs $0 LLM extraction for v7 | **verified** |
| F6 | Genesis v7 is the strongest validated architecture in this project | frozen six 86/120; dev60 44/60; arm-C 35/60; v8/v9/v10/v11/v12 and RAG did not beat it significantly | **verified** |
| F7 | Arm-C structured fact-index architecture is end-to-end better than v7 | conv-41 dev60 35/60 (58.3%) vs v7 44/60 (73.3%); avg ctx 705 tok | **verified negative** |
| F8 | DeepSeek D1 extraction is reliable enough for semantic memory | Phase-17 audit precision .464/recall .394; arm-C dev collapse; Phase-18 only proves parse/support formatting | **verified negative** |
| F9 | Sentence-level multi-vector indexing (v11) improves LoCoMo memory | Phase-16 sentence gain withdrawn (budget defect); v11 unconfirmed; frozen partition never confirmed | **withdrawn / unconfirmed** |
| F10 | Query-conditioned compiler v10 beats v7 | offline gate failed (coverage 44.8% vs 44.9%, fixed top-60 2.6× context) | **verified negative** |
| F11 | Coverage retrieval v9 is a cheap universal win | dev 46/60 vs 44/60, p=0.687, 2.5× context; not adopted | **verified negative** |
| F12 | Rule-fact v12 improves list questions | 14/30 ties v7 14/30 | **verified negative** |
| F13 | Self-hosted Supermemory store is mapped and extracted fairly for the final comparison | 10 namespaces exact IDs/content; 272 docs done; every doc ≥1 memory; 4,856 memories stable 90 s; one contamination repaired | **verified** |
| F14 | The Phase-18 checkpoint fix removes the save bloat | 869 MB→9.5 MB with dedupe; 100 rapid saves→2 writes; atomic/legacy/crash/error tests pass | **verified** |
| F15 | LongMemEval-S sealed partition was evaluated | sealed; not opened (preconditions unmet; budget insufficient for matched SM store) | **forbidden** |
| F16 | Genesis is state of the art / universal winner / beats hosted Supermemory | no hosted-product test; 200-question single-harness sample | **forbidden** |
| F17 | Final accounting is within budget | raw ledger 18.7878; +0.1298 = 18.9176 ≤ 19.6995; raw guard 19.44; remaining 0.6522/0.7819 | **verified** |
| F18 | Prior mathematical proofs are correct as corrected | `VERIFIED_PROOFS.tex` + offline relation tests (initial state bᵀp₀, Fano, coding, complexity, envelopes) | **verified** |

## Retained historical claims

Phase-13/16/17 claims remain as recorded in `phase13/CLAIMS_REGISTER.md`,
`phase16/CLAIMS_REGISTER.md`, and `phase17/CLAIMS_REGISTER.md`. The Phase-16
sentence-budget gain (C31) and all oracle-index-as-end-to-end-memory claims
are invalid/forbidden. Phase-17 v7 default remains validated. All negative
results and errata are preserved in the repository and review archive.
