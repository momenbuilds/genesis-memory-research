# Development results: conv-41 (disjoint from the frozen six)

60 questions precommitted by category (`phase13/dev_protocol.json`); same
reader/judge and answer harness.  Dev-only; none of the frozen conclusions are
re-estimated from these runs.

| arm | correct | accuracy | Wilson 95% | context tokens | cost USD |
|---|---|---|---|---|---|
| v7 reference | 44/60 | 73.3% | [61.0, 82.9] | 1,635 | 0.2084 |
| v8 reader prompt | 45/60 | 75.0% | [62.8, 84.2] | 1,635 | 0.2013 |
| v9 coverage retrieval + v8 prompt | 46/60 | 76.7% | [64.6, 85.6] | 4,077 | 0.2358 |
| Supermemory existing store | 44/60 | 73.3% | [61.0, 82.9] | 2,603 | (search only) |

By type:

| type | v7 | v8 | v9 | Supermemory |
|---|---|---|---|---|
| multi-hop | 9/15 | 10/15 | 10/15 | 9/15 |
| temporal | 13/15 | 14/15 | 15/15 | 15/15 |
| open-domain | 5/8 | 5/8 | 5/8 | 3/8 |
| single-hop | 15/15 | 15/15 | 15/15 | 13/15 |
| adversarial | 2/7 | 1/7 | 1/7 | 4/7 |

Paired discordance: v7 vs v8 1 win / 2 losses (57 ties, p=1.0); v7 vs v9 2 wins /
4 losses (54 ties; sign p=0.6875).  The +1 and +2 net gains are not
statistically distinguishable from zero.  v9's gain costs 2.5x context and
~13% more spend; its temporal gains coincide with the v8 prompt, not with
coverage retrieval specifically.  The offline coverage simulation (earlier)
predicted larger coverage gains; at the reader level they did not materialise
on 60 questions.

## Decision

- Do **not** replace v7 with v8 or v9 on this evidence; keep v7 as the default.
- Do **not** run a frozen confirmation for a non-significant 2-question dev
  gain; that would be noise-fitting.
- Reject the hypothesis that coverage retrieval is a cheap universal win.  It
  is a plausible targeted arm for list questions, but conv-41 has only 8 such
  questions, so it cannot be resolved without more data.
- Supermemory remains a statistical tie across three conversations
  (conv-26/30: 34/40 vs 36/40, p=0.625; conv-41: 44/44, p=1.0).

## Local embedding validation (offline, free)

`phase13/analysis/local_embedding_dev.json`: on the same 60 questions and 419
turns, bge-small queries in 5.05 ms (p95 6.4), bge-base in 11.2 ms (p95 14.0);
ingest 5.8 s / 17.4 s; all-gold@30 39/60 (small) and 41/60 (base).  Remote v7
search averages 1,070 ms end-to-end, so local retrieval is ~100-200x faster at
query time, but accuracy at the reader level remains unmeasured for local
encoders.  Not adopted as default.
