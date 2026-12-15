# Matched 40-question result — Genesis v7 vs self-hosted Supermemory

Same benchmark, reader (`deepseek-v4.1-flash-1214-uncensored`), judge (`deepseek-v4.1-flash`), prompts, `searchLimit=30`, and question set. Supermemory is the actual Phase-7 self-hosted server (v0.0.9) over its existing database; no document was re-ingested (namespace document counts unchanged: locomo0 19, locomo1 19, locomo2 32).

| split | system | correct | acc | multi-hop | temporal | avg ctx tok | search ms |
|---|---|---|---|---|---|---|---|
| dev 20 | Genesis v7 | 18/20 | 0.90 | 7/8 | 9/10 | 1,614 | 3,990 |
| dev 20 | Supermemory local | 16/20 | 0.80 | 6/8 | 8/10 | 2,446 | 145 |
| reserved 20 | Genesis v7 | 18/20 | 0.90 | 4/6 | 13/13 | 1,728 | 3,007 |
| reserved 20 | Supermemory local | 18/20 | 0.90 | 4/6 | 13/13 | 3,089 | 70 |

Paired: dev 3-1 (sign p=0.625); reserved 0-0 (p=1.000); pooled 3-1 (p=0.625).

Reading: **no statistically detectable difference.** On the independent reserved set the two systems answered exactly the same 18/20 questions (both miss conv-30-q4 and conv-30-q11, multi-hop). On dev Supermemory missed 3 questions Genesis answered and answered 1 Genesis missed. Supermemory's extractions need 51–79% more reader context but search is 21–43× faster because its embeddings are local.

Tokens are reader context per question (MemoryBench `avgContextTokens`). Search latency is the report's mean search component; Genesis includes a network embedding round-trip, Supermemory's local bge embedding does not.
