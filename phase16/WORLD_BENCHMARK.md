# World-state synthetic benchmark (Phase 16)

> **Erratum:** the sentence-arm budget and fact-index evaluation below are
> corrected in `../PHASE_16_BENCHMARK_ERRATUM.md`; the sentence gain disappears
> under the corrected budget.

The Phase-15 generator is withdrawn (`../PHASE_15_BENCHMARK_ERRATUM.md`).
This benchmark generates facts first and text second:

1. World: person, predicate, value, event time, validity interval, speaker,
   negation, modality, source turn.
2. Rendering: each fact is placed in a turn whose speaker is the fact's owner.
   No answer is attributed to a person who did not say it.
3. Questions and answers are produced by executable queries over the same
   world state; support fact IDs and source turn IDs are attached.
4. Validation checks:
   - speaker of every source turn equals the fact speaker;
   - every question has non-empty evidence;
   - every gold value appears in its source turn;
   - list answers equal the executable query result;
   - counterfactual mutations (attribution/date) change the answer.
5. Dev seed 1601; frozen eval seed 1605.  Zero validation errors in both.
   Hashes: `results/world_protocol.json`.

Representations A–H are rendered from identical worlds: one fact per turn,
multi-fact separate sentences, one compound sentence, related, unrelated,
contradictions, distributed sessions, aliases/distractors.

## Frozen eval result (300-word context budget)

| representation | turn support | sentence support | fact-index support | index words |
|---|---|---|---|---|
| A one/turn | 0.917 | 0.917 | 1.000 | 15.9 |
| B separate sentences | 0.900 | **0.938** | 1.000 | 21.5 |
| C single sentence | 0.900 | **0.938** | 1.000 | 25.3 |
| D related | 0.900 | 0.900 | 1.000 | 15.9 |
| E unrelated | 0.887 | **0.938** | 1.000 | 39.4 |
| F contradictions | 0.912 | **0.938** | 1.000 | 27.1 |
| G distributed | 0.917 | 0.917 | 1.000 | 15.9 |
| H aliases | 0.917 | 0.917 | 1.000 | 15.9 |

Sentence indexing helps exactly where facts are separated by sentence
boundaries (B, C, E, F); it is neutral when one fact already occupies one turn
(A, D, G, H).  The entity-predicate fact index reaches full support at 5–13%
of the turn context, but it is an oracle over correct extracted facts, not a
deployable extractor.  C is a compound-sentence case and its gain is small;
clause-level splitting is needed for it and is not claimed here.

The deterministic harness does not use an LLM judge.  This is a mechanism test,
not a leaderboard.
