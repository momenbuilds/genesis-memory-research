# Phase-14 precommit (written before v10 paid evaluation)

Development data: `phase14/dev_protocol.json` (48 questions, 4 LoCoMo
conversations, 37 list/count, 8 temporal, 3 single-hop).  Exposed data,
development only.

## Stage budget

At most **$1.50** new experimental spend (raw ledger guard remains $19.44;
stage ceiling will be checked before every run).  Coding-agent inference is
accounted separately and is not part of this allowance.

## Cheap gate (offline, free)

Run v7, fixed-k, RRF, MMR and v10 retrieval on the 48 questions with the same
local encoder.  Primary offline metric: **gold answer-item coverage** (literal
distinct items present in selected turns), secondary: evidence-turn recall,
context characters, latency.

Continue to paid evaluation only if v10 improves mean gold-item coverage by
**≥10 absolute percentage points** over v7 with context ≤1.5x v7.

## Paid gate

Matched reader/judge.  Continue only if v10 improves answer accuracy by **≥3
questions of 48 (6.25 points)**, with mean context ≤1.5x v7 and no more than
1.5x total cost.  Report paired discordance and a sign/permutation test; do not
call a 1–2 question difference progress.

## Stop rule

If either gate fails, keep Genesis v7 as the default, record the negative
result, and do not open the sealed LongMemEval set.  If both pass, freeze v10
(commit hash, prompts, thresholds, sample hash) before touching the independent
set.
