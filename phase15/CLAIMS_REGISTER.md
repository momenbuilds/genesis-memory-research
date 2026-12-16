# Phase-15 claims register

| id | claim | evidence | status |
|---|---|---|---|
| C13 | Sentence multi-vector improves LoCoMo dev list accuracy 14→20/30 | `results/paid_list_compare.json`, p=0.0703 | preliminary, exposed dev |
| C14 | List-routed multi-vector improves full dev 28→34/48 | `results/paid_full_router.json`, p=0.0703, 1.13× context | preliminary, exposed dev |
| C15 | The gain generalizes to a held-out set | synthetic 19→18/50, 2.47× context | **INVALID (erratum); generator attribution defect** |
| C16 | Local BGE-base matches remote accuracy at matched depth | 39/60 vs 44/60 top-30 | rejected |
| C17 | Encoder difference alone explains the Phase-14 local gap | depth + encoder both matter | corrected |
| C18 | Literal item coverage measures answer completeness | 18/20 audit; numeric and alias failures | limited metric |
| C19 | Atomic/sentence retrieval is novel | prior art (Dense X, RAPTOR, ColBERT, GraphRAG) | forbidden claim |
| C20 | v7 remains strongest validated default | external confirmation absent for v11 | verified |
| C21 | The sealed LongMemEval set was opened | not opened | verified negative |

No claim of state of the art, competitor win, or universal generalization.
The LoCoMo development set is exposed; all Phase-15 numbers from it are
developmental.
