# v11 equal-budget ablation (30 list/count dev questions)

The Phase-15 gain was 14→20/30 at 1.21× context.  This run adds equal-character
controls with the same reader/judge/prompts.

| arm | correct | mean chars | mean prompt tokens |
|---|---|---|
| v7 top-30 | 14/30 | 5,395 | 2,014 |
| multi-vector full (top-30 sentence ranking) | 18/30 | 6,517 | — |
| multi-vector equal characters | **18/30** | 5,402 | 1,999 |
| v7 expanded to 6,500 chars | 15/30 | 6,517 | — |

Equal-character multi-vector beats v7 by **+4/30** (paired 1 win / 5 losses for
v7; sign p=0.219).  The gain therefore is not explained by extra context alone;
multiple embeddings contribute.  But p=0.219 misses the precommitted ≤0.20
threshold and the sample has only 6 discordant questions.  Reader/judge
variability and context order were not separately randomized.

**Decision:** keep v11 as an unconfirmed promising arm; do not promote it, and
do not open the sealed LongMemEval-S set.
