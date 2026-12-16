# Phase-15 precommit (before Stage C paid evaluation)

Development data: `phase14/dev_protocol.json` (48 exposed LoCoMo questions).
Stage A/B are offline. Encoder: production `text-embedding-3-small` with
cached/Python and TS caches reconciled; local BGE only for the explicit
encoder confound.

## Stage B gate (offline, passed before Stage C)

Targeted subset: 30 list/count questions. Candidate: **multi-vector sentence
index** — each turn is indexed by its sentence views; a turn's score is the
maximum sentence similarity; the original turn is reconstructed in context up
to a 6,500-character budget.

Result: literal item coverage 0.603 vs v7 0.467 (+13.6 points), semantic
coverage 0.681 vs 0.516, context 1.21x v7. Gate was +10 points at ≤1.5x; passed
on the targeted list subset. Overall 48-question literal gain was +7.4 points,
so no universal claim.

## Stage C paid gate

Same 30 list questions, same reader (`deepseek-v4.1-flash-1214-uncensored`),
same judge and official LoCoMo prompts. Continue only if:

- accuracy improves by **≥3 questions of 30 (10 points)**, and
- mean context is ≤1.5x v7, and
- paired discordance is reported and the sign test is ≤0.10.

A 1–2 question gain is not promotion. If it fails, keep v7 and do not open the
sealed LongMemEval set. Stage-C spend cap: $0.50. Total Phase-15 development
ceiling $2.50.

## Frozen candidate

If Stage C passes, freeze provider code, embedding configuration, context
budget, prompts and sample hashes before opening `phase14/independent_protocol`.

## Stage C addendum (before full-dev run)

After the targeted list result (v7 14/30 vs multi-vector 20/30, 1.21x context,
paired 1/7, p=0.070), evaluate the deployable router: multi-vector for
list/count questions, production v7 top-30 for all others. Promote if overall
48-question accuracy improves by ≥3 questions and the list gain is retained.

## Synthetic independent addendum (before run)

A 50-question procedurally generated benchmark (`phase15/synth_protocol.json`,
seed 20261216) is frozen before evaluation. It is a mechanism test, not a
standard leaderboard. Promote only if v11 beats v7 by ≥3/50 with context
≤1.5x. This does not replace the sealed LongMemEval-S set.
