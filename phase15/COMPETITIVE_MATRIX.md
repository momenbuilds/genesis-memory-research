# Competitive matrix (Phase 15)

| system | data / status | accuracy | context | latency | notes |
|---|---|---|---|---|---|
| Genesis v7 | LoCoMo frozen six (exposed for diagnosis) | 86/120 (71.7%) | 1,619 tok | 1,092 ms search | strongest validated default |
| RAG | same | 81/120 (67.5%) | 8,727 tok | 2,316 ms | not significantly better |
| Supermemory local | conv-41 dev | 44/60 (73.3%) | 2,603 tok | 88 ms | tie, p=1.0 |
| Genesis v11 multi-vector | LoCoMo dev list 30 | 20/30 vs v7 14/30 | 1.21× | 2.45 ms retrieval (2.86x index) | dev-only reader, p=0.070 |
| Genesis v11 router | LoCoMo dev 48 | 34/48 vs v7 28/48 | 1.13× | 2.45 ms retrieval | dev-only reader |
| Genesis v11 router | synthetic 50 | 18/50 vs v7 19/50 | 2.47× | 2.45 ms retrieval | dev-only reader, precommit failed |
| Local BGE-base | conv-41 dev 60 | 39/60 vs remote 44/60 | local | 11 ms embedding | not adopted |

Storage: not measured on a common basis; sentence views multiply index entries
per turn.  No row supports a superiority claim over external systems.
