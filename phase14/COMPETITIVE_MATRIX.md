# Updated competitive matrix (Phase 14)

Matched reader/judge where noted. All figures are from this project's records;
no external vendor number is copied into a matched column.

| system | data | accuracy | context tokens | search latency | notes |
|---|---|---|---|---|---|
| Genesis v7 | LoCoMo frozen six, 120 q | **86/120 (71.7%)** | 1,619 | 1,092 ms | cluster CI [62.5, 82.5] |
| compact hybrid | same | 80/120 (66.7%) | 1,588 | 1,116 ms | paired 10–4, p=0.18 |
| RAG | same | 81/120 (67.5%) | 8,727 | 2,316 ms | paired 17–12, p=0.46 |
| Supermemory local | conv-41 dev 60 q | 44/60 (73.3%) | 2,603 | 88 ms | paired 5–5, p=1.0 vs v7 44/60 |
| Supermemory local | conv-26/30 matched 40 q | 34/40 | — | — | paired 3–1 vs v7 36/40, p=0.625 |
| Genesis v8 prompt | conv-41 dev 60 q | 45/60 | 1,635 | cached | +1, p=1.0 |
| Genesis v9 coverage | conv-41 dev 60 q | 46/60 | 4,077 | 1,074 ms | +2, p=0.6875; not adopted |
| Genesis v10 compiler | 48-q offline dev | gate failed | 1.45× v7 | 22 ms offline | no paid run |

Storage: not measured on a common basis; Supermemory's store is
1,221 memories for three conversations (Phase 8 analysis), v7 stores turn
texts plus embeddings. Do not compare storage without a common accounting.

No row supports a claim of superiority over leading competitors. The only
defensible claims are: v7 is more accurate per context token than the RAG
baseline on this partition, and it ties the self-hosted Supermemory store.
