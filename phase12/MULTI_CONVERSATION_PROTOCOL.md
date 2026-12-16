# Precommitted multi-conversation protocol (not executed)

Purpose: a genuinely conversation-level split, not a question split inside
conv-26/30.  Histories are disjoint; no test answers were inspected while
choosing or tuning.  The protocol is frozen in
`phase12/multi_conversation_protocol.json`.

## Split

- Untouched conversations: **conv-43, conv-44, conv-47, conv-48, conv-49,
  conv-50**.  (conv-26/30 = dev/reserved; conv-41 = Phase-7 temporal pilot;
  conv-42 = Phase-11/12 independent split.)
- Questions: the first **20** qa entries of each conversation, in dataset order,
  all categories.  No question-level selection after seeing outcomes.
- Systems: Genesis v7 (dense+compact) and Genesis hybrid (compact).  Optional
  third arm: standard RAG (expensive; see cost table).
- Same reader `deepseek-v4.1-flash-1214-uncensored`, judge
  `deepseek-v4.1-flash`, LoCoMo prompt, searchLimit 30.
- Analysis: per-conversation accuracy, pooled accuracy with conversation
  bootstrap, paired discordance, by type; report every conversation, not only
  the pooled mean.  No tuning on these conversations.

## Cost projection (from actual Phase-12 per-question ledger deltas)

Observed: v7 20q ≈ $0.0606, hybrid 20q ≈ $0.0601, RAG 20q ≈ $0.1044 (reader +
judge + embeddings/extraction).  The existing ledger guard leaves **$0.1303**
(ledger 4.5697 vs cap 4.70).  The historical $0.1298 adjustment is separate.

| design | evaluations | projected | affordable under guard? |
|---|---|---|---|
| 6 conv × 20 q × 2 systems (v7+hybrid) | 240 | ≈ $0.72 | no |
| 6 conv × 20 q × 1 system | 120 | ≈ $0.36 | no |
| 4 conv × 10 q × 2 systems | 80 | ≈ $0.24 | no |
| 2 conv × 10 q × 2 systems (minimal) | 40 | ≈ $0.12 | at the limit, underpowered |
| 6 conv × 20 q × 3 systems (+RAG) | 360 | ≈ $1.35 | no |

The full protocol is therefore **not run**.  It would require a new budget
authorisation or a cheaper reader.  Do not spend the remaining guard on a
2-conversation pilot and call it generalisation.

## Runnable procedure

For each conversation, write a one-sample LoCoMo file (that conversation only,
`qa[:20]`), run MemoryBench for each system with a fresh run id, restore the
original `locomo10.json` and verify its sha256
`79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`, then analyse
the per-question reports.  The exact commands are the Phase-11/12 commands with
the sample id and run id changed; `phase12/run_multi_protocol.py --dry-run`
prints the projected commands and refuses to execute without a raised cap.
