# Scientific claims register

Status: **verified**, **verified negative**, **withdrawn**, or **forbidden**.

| id | Claim | Evidence | Status |
|---|---|---|---|
| F1 | On the final 200-question all-conversation LoCoMo sample, Genesis v7 scores 154/200 (77.0%) and self-hosted Supermemory 159/200 (79.5%) | `evaluation/results/final_results.json`, `FINAL_BENCHMARK_RESULTS.csv` | verified |
| F2 | Genesis v7 beats Supermemory | paired 10 wins / 15 losses / 175 ties; exact sign p=0.4244; conversation-cluster bootstrap 95% CI [-5.0, 0.0] pp | **verified negative / forbidden** |
| F3 | Genesis v7 sends fewer context tokens than Supermemory | 1,605 vs 2,636 avg tokens/question (−39.1%) | verified |
| F4 | Supermemory query search is faster in this setup | mean 874 ms vs 1,786 ms (local bge vs remote dense) | verified |
| F5 | Supermemory ingestion is expensive relative to v7's extraction-free index | $7.9272 measured LLM extraction for 203 new documents vs $0 LLM extraction for v7 | verified |
| F6 | Genesis v7 is the strongest validated architecture in this project | frozen six 86/120; dev60 44/60; arm-C 35/60; no candidate produced a significant improvement | verified |
| F7 | Structured fact-index arm-C is end-to-end better than v7 | conv-41 dev60 35/60 (58.3%) vs 44/60 (73.3%); avg context 705 vs 1,635 tokens | **verified negative** |
| F8 | DeepSeek extraction is reliable enough for semantic memory | strict extraction audit precision .464 / recall .394; arm-C dev collapse; final extraction only proves parse/format stability | **verified negative** |
| F9 | Sentence multi-vector indexing (v11) improves LoCoMo memory | sentence gain withdrawn after a budget defect; never confirmed on a held-out partition | **withdrawn / unconfirmed** |
| F10 | Query-conditioned compiler v10 beats v7 | failed the precommitted offline coverage gate | **verified negative** |
| F11 | Coverage retrieval v9 is a cheap universal win | 46/60 vs 44/60, p=0.687 at 2.5× context; not adopted | **verified negative** |
| F12 | Rule-fact semantic memory v12 improves list questions | 14/30 tied v7 14/30 | **verified negative** |
| F13 | Supermemory store was mapped and extracted fairly for the final comparison | 10 namespaces exact IDs/content; 272 docs done; every doc ≥1 memory; 4,856 memories stable 90 s; one contaminated document repaired | verified |
| F14 | Checkpoint fix removes save bloat and repeat-write bottleneck | 869→9.5 MB dedupe; 100 rapid saves→2 writes; atomic/legacy/crash/error tests pass | verified |
| F15 | The sealed LongMemEval-S partition was evaluated | partition not opened; preconditions unmet and budget insufficient for a matched store | **forbidden** |
| F16 | Genesis is state of the art / universal winner / beats hosted Supermemory | no hosted-product test; 200-question single-harness sample | **forbidden** |
| F17 | Final accounting is within budget | raw ledger 18.7878; reconciled 18.9176 ≤ 19.6995; raw guard 19.44; remaining 0.6522 / 0.7819 | verified |
| F18 | Corrected mathematics in the proof notes is checked | `docs/proofs/` and offline relation tests (bᵀp₀, Fano, coding, complexity, envelopes) | verified |

## Withdrawn or forbidden historical claims

- The earlier sentence-budget gain is withdrawn after the reconstruction defect
  was reproduced; no sentence-index advantage is claimed.
- Oracle fact-index lookups are API consistency checks, not end-to-end memory.
- No state-of-the-art, universal-generalisation, hosted-Supermemory, or
  external-submission claim is made.
- All failed/rejected ideas remain negative results; they are not promoted as
  validated contributions.
