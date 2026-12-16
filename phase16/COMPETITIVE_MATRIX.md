# Competitive matrix (Phase 16)

| system | data / status | accuracy | context | latency | notes |
|---|---|---|---|---|---|
| Genesis v7 | LoCoMo frozen six (exposed) | 86/120 (71.7%) | 1,619 tok | 1,092 ms search | strongest validated default |
| RAG | same | 81/120 (67.5%) | 8,727 tok | 2,316 ms | not significantly better |
| Supermemory local | conv-41 dev | 44/60 (73.3%) | 2,603 tok | 88 ms | tie, p=1.0 |
| v11 multi-vector | LoCoMo dev list | 20/30 vs 14/30 | 1.21× | 2.45 ms retrieval | dev-only, p=0.070 |
| v11 equal-character | same 30 | 18/30 vs 14/30 | 1.00× chars | 2.45 ms | p=0.219; unconfirmed |
| sentence index | world eval B/E/F | support 0.938 vs 0.900 | 300-word cap | n/a | mechanism test |
| fact index (oracle) | world eval 8 modes | 320/320 exact | 5–13% of turn words | index lookup | oracle, not deployable |
| local BGE-base | conv-41 60 | 39/60 vs remote 44/60 | local | 11 ms embedding | not adopted |

No row supports a state-of-the-art claim.  World-benchmark scoring is
deterministic and is not comparable to LoCoMo judge scores.
