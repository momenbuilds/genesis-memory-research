# Real-conversation extraction audit (Phase 17)

Sample: 100 LoCoMo development turns from conv-26/30/41/42, selected by a
precommitted diversity heuristic (multi-sentence, pronouns, relative time,
correction/negation), hash `a8892cc9...` (`real_turns_protocol.json`).

Models: reference `claude-haiku-5.5`, candidate `deepseek-v4.1-flash`.
Reference output: 132 facts; candidate: 112.  Both requested full tuples and
source quotes.

| metric | candidate vs reference |
|---|---|
| strict tuple precision | 0.464 |
| strict tuple recall | 0.394 |
| unsupported object rate | 0.000 |
| speaker attribution | 1.000 |
| temporal agreement on matched facts | 0.846 |
| negation agreement | 0.981 |
| modality agreement | 1.000 |
| duplicate rate | 0.045 |

Reference object support in source: 0.977.  The reference is itself an
LLM annotation, not human gold; it contains at least one low-quality fact
("Melanie" as an object) and 2.3% unsupported objects.  Precision against it is
a lower bound on candidate error because it misses valid facts.  A 7-fact
manual spot-check found the source quotes present, including the negated
"haven't done pottery yet" case, but this is not exhaustive.

## Pipeline failure

The first candidate run used `max_tokens=1200` on a reasoning model and returned
empty content for 98/100 turns.  A retry at 3000 recovered 112 facts.  A batched
extraction over four conversations (260 requests of 8 turns) produced 224/260
unparseable/truncated responses and only 444 facts; predicate normalization was
poor (top predicates `is`, `has been`, `feels`).  That extraction is not
sufficient for an end-to-end index.  The batch cost is recorded; it is a
negative engineering result, not a memory-architecture result.

Total extraction-audit spend: **$0.5588**; batch attempt **$0.3420**.  This
exceeded the Phase-17 Stage-B cap of $0.75 (total $0.9028 with other Stage-B
items); the overrun is recorded and no further paid development was run.
