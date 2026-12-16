# Phase-14 claims register

| id | claim | evidence | status |
|---|---|---|---|
| C1 | v7 scored 86/120 on the frozen six LoCoMo questions | `phase13/frozen_results.json` | verified |
| C2 | RAG scored 81/120 at 5.4× v7 context | same | verified |
| C3 | v7 vs RAG difference is not significant | paired 17–12, p=0.458 | verified |
| C4 | v7 ties self-hosted Supermemory on conv-41 | 44/60 each, 5–5, p=1.0 | verified |
| C5 | incomplete evidence coverage dominates list errors | 12/34 errors, all strict-subset contexts | verified on exposed data |
| C6 | coverage greedy has a 1−1/e guarantee | only under cardinality; **not** our knapsack | corrected |
| C7 | gold evidence atoms are known and optimisable | false; deployment uses estimates | forbidden claim |
| C8 | v10 improves coverage by ≥10 points | false, 0.448 vs 0.449 | rejected |
| C9 | stronger reader solves the remaining errors | 16/20 vs 15/20; oracle 14/20 | not supported |
| C10 | local BGE-base preserves reader accuracy | 35/60 vs 44/60 remote | rejected |
| C11 | Genesis beats Supermemory | ties on 40 and 60 matched questions | forbidden claim |
| C12 | frozen six are an untouched confirmation set | they were audited after execution | forbidden claim |

Uncertainty: conversation-cluster bootstrap for C1 is [62.5%, 82.5%].
Paired tests are sign tests over discordant questions; they do not establish
equivalence.
