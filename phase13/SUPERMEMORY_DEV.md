# Direct Supermemory comparison on the development conversation (conv-41)

Matched reader (`deepseek-v4.1-flash-1214-uncensored`), judge
(`deepseek-v4.1-flash`), 60 precommitted questions, same answer prompt and
search limit.  Self-hosted `supermemory-server-v0.0.9`, existing namespace
`locomo2` (32 documents, 555 memories), queried read-only through
`supermemory_existing`; no re-ingestion and no paid Supermemory extraction
calls.  The local engine uses its own bge-base embeddings.

| system | correct | accuracy | avg context tokens | search ms |
|---|---|---|---|---|
| Genesis v7 | 44/60 | 73.3% | 1,635 | 1,070 (remote embedding) |
| Supermemory (existing store) | 44/60 | 73.3% | 2,603 | 88 (local embedding) |
| paired | — | 5 wins / 5 losses | — | sign p = 1.0 |

By type:

| type | v7 | Supermemory |
|---|---|---|
| multi-hop | 9/15 | 9/15 |
| temporal | 13/15 | 15/15 |
| open-domain | 5/8 | 3/8 |
| single-hop | 15/15 | 13/15 |
| adversarial | 2/7 | 4/7 |

Interpretation: no accuracy difference at this sample size; the systems fail on
different questions.  Supermemory's local embedding makes retrieval ~12x
faster and its answers are more accurate on temporal questions, while v7
answers single-hop and open-domain questions better and uses ~37% less
context.  This replicates the Phase-10 conv-26/30 result (34/40 vs 36/40,
3-1, p=0.625) on a third conversation: a tie, not a win or a loss.

Caveat: the existing store was built in Phase 7 with the same reader model and
local bge-base; it is the self-hosted engine, not the hosted product.
