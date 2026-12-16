# Independent conversation-level split (conv-42, 20 questions)

Precommitted before running: `phase11/indep_split_manifest.json` fixes conv-42,
qa indices 0–19, reader/judge, searchLimit 30 and the provider.  Conv-42 was not
used in the Phase-7 pilot (conv-26/30/41) or the Phase-9/10 dev/reserved sets
(conv-26/30).  No prompt, retrieval or question change was made after seeing the
outcome.

## Result

| system | correct | acc | 95% Wilson | temporal | multi-hop | open-domain | ctx tokens |
|---|---|---|---|---|---|---|---|
| Genesis v7 | 14/20 | 0.70 | [0.48, 0.86] | 10/11 | 3/5 | 1/4 | 1,504 |

Mean search 1,069 ms; 1,504 context tokens per question.

For comparison, the Phase-9/10 numbers are dev 18/20 (0.90, Wilson
[0.70,0.97]), reserved 18/20 (0.90, same interval), pooled 36/40 (0.90,
[0.77,0.96]).  The independent-split difference is **not statistically
significant at n=20**: Fisher exact 14/20 vs 18/20 gives p≈0.235; 14/20 vs the
pooled 36/40 gives p≈0.070.  It is a lower point estimate on one new
conversation, not proof that v7 fails to generalise and not proof that it does.

## Honest reading

- v7's 90% is **not uniform across conversations**.  A new conversation with a
  different distribution (626 turns, 29 sessions; open-domain 4/20,
  multi-hop 5/20) lands at 70%.
- The drop is concentrated in open-domain (1/4) and multi-hop (3/5), while
  temporal stays 10/11.  One conversation cannot separate conversation
  difficulty, question mix and architecture.
- No matched baseline was completed in Phase 11.  Phase 12 completed compact
  hybrid and standard RAG on the same questions: both 15/20, so v7 has no
  advantage on this split; see `phase12/CONV42_BASELINES.md`.  The earlier
  aborted Phase-11 RAG attempt is preserved as a log and is not evidence.
- The first v7 attempt (`run_indep_conv42.log`) failed during ingest with an
  embedding timeout; the successful run used the new persistent embedding cache
  and a new run id (`mb-p11-indep-conv42b`).  The failed checkpoint is preserved
  as an infrastructure record, not a model result.

## Consequence

Report v7 as **strong on two conversations, 0.70 on a third**, with wide
intervals; Phase 12 baselines are 15/20 (compact hybrid and RAG), so do not
claim an advantage on the third or conversation-level generalisation/SOTA.  A defensible
next evaluation is a multi-conversation split with a baseline and a precommitted
question sample, which is outside the remaining Phase-11 budget.
