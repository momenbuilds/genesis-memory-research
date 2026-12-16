# Competitive matrix (Phase 17)

| system | data / status | accuracy | context | latency | notes |
|---|---|---|---|---|---|
| Genesis v7 | LoCoMo frozen six (exposed) | 86/120 (71.7%) | 1,619 tok | 1,092 ms search | validated default |
| RAG | same | 81/120 (67.5%) | 8,727 tok | 2,316 ms | not significantly better |
| Supermemory local | conv-41 dev | 44/60 (73.3%) | 2,603 tok | 88 ms | tie, p=1.0 |
| v11 multi-vector | LoCoMo dev list | 20/30 vs 14/30 | 1.21× | 2.45 ms retrieval | unconfirmed |
| v11 equal-token | same 30 | 18/30 vs 14/30 | 2,014 vs 1,999 prompt tok | 2.45 ms | p=.219 |
| v12 rule facts | same 30 | 14/30 vs 14/30 | — | — | no gain |
| FactIndex (oracle) | world eval | 40/40 unique exact | 5–13% of turn words | index lookup | API only |
| Real extraction | 100 LoCoMo turns | precision .464 / recall .394 | — | — | vs LLM reference |
| Batch extraction | 4 convs | 224/260 failed | — | — | engineering negative |

No state-of-the-art or superiority claim.  World-benchmark deterministic scores
are not comparable to LoCoMo judge scores.  The sealed independent set remains
closed.
