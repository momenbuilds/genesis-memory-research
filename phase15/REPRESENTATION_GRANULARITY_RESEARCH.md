# Representation granularity research (Phase 15)

## Question

Is a conversation turn the right memory unit?  A turn can contain several
independent facts, corrections, negations and temporal constraints.  Indexing it
as one vector may dilute any one of them.

## Prior art (verified metadata)

- Chen et al., *Dense X Retrieval: What Retrieval Granularity Should We Use?*
  arXiv:2312.06648 (propositions).
- Sarthi et al., *RAPTOR: Recursive Abstractive Processing for Tree-Organized
  Retrieval*, arXiv:2401.18059.
- Gutiérrez et al., *HippoRAG: Neurobiologically Inspired Long-Term Memory for
  Large Language Models*, arXiv:2405.14831.
- Edge et al., *From Local to Global: A Graph RAG Approach to Query-Focused
  Summarization*, arXiv:2404.16130.
- Mem0, arXiv:2504.19413; Zep/Graphiti, arXiv:2501.13956.
- Khattab & Zaharia, *ColBERT*, arXiv:2004.12832 (late interaction).

Atomic facts, propositions, event extraction, multi-vector and mixed-resolution
retrieval already exist.  **No mechanism here is claimed as novel.**  The
contribution is a controlled comparison with matched reader/judge and a
reported failure to generalize a development-set gain.

## Implementations

`phase15/representations/multi_vector.py` implements sentence views with
full-turn reconstruction.  `phase15/run_granularity.py` implements:

| arm | unit | context |
|---|---|---|
| v7 | turn | turn, top-30 |
| sentence | sentence | sentence, char budget |
| clause (proposition proxy) | clause | clause, char budget |
| event | event-cued clause | clause, char budget |
| multi-vector | turn scored by max sentence | full turn, char budget |
| mixed | best of turn/sentence per turn | derived or full |
| exhaustive | all clauses matching query/entity | clause, char budget |

The clause extractor is rule-based, not an LLM proposition extractor; it does
not populate subject/relation/object fields, so it is a proxy, not a complete
proposition schema.

## Encoder and depth confounds (fixed)

| arm | literal item coverage | semantic coverage | evidence recall | context chars |
|---|---|---|---|---|
| remote, k=20 | 0.417 | 0.496 | 0.685 | 3,586 |
| remote, k=30 | **0.433** | **0.532** | **0.710** | 5,340 |
| local BGE-base, k=20 | 0.349 | 0.394 | 0.605 | 3,460 |
| local BGE-base, k=30 | 0.387 | 0.453 | 0.658 | 5,141 |

Depth explains part of the Phase-14 local/remote gap; encoder quality explains
the rest.  A matched local top-30 reader run scored **39/60** vs remote top-30
**44/60**, so the earlier 35/60 local top-20 was not an encoder-only effect.

## Granularity results (remote encoder, dev 48, char budget 6,500)

| arm | literal | semantic | evidence recall | chars |
|---|---|---|---|---|
| v7 turn top-30 | 0.433 | 0.532 | 0.710 | 5,340 |
| sentence | 0.473 | 0.560 | 0.823 | 6,569 |
| clause | 0.468 | 0.575 | 0.832 | 6,573 |
| event | 0.270 | 0.343 | 0.434 | 6,554 |
| multi-vector | **0.507** | **0.625** | 0.800 | 6,509 |
| mixed | 0.397 | 0.473 | 0.792 | 2,832 |
| exhaustive clause scan | 0.417 | 0.497 | 0.755 | 6,314 |

On the 30 list/count questions, multi-vector reached literal **0.603** vs v7
**0.467** (+13.6 points) at 1.21× context.  This passed the precommitted Stage-B
offline gate on the targeted subset, so a paid Stage-C test was allowed.

The exhaustive baseline scans every clause in the history, keeps clauses
matching query terms or entities, deduplicates by source, and caps context at
6,500 characters.  Its ingestion is rule-based and free; its query scans 6,045
clauses per question, and it reached only 0.417 literal / 0.497 semantic, worse
than v7.  A full-history LLM map-reduce was not run because it would separate
ingestion extraction cost from query cost by orders of magnitude and exceed the
stage budget; the clause scan is the cheap ceiling test, not a substitute.

## Paid Stage C: 30 list questions

| system | correct | literal coverage | mean context chars |
|---|---|---|---|
| v7 top-30 | 14/30 | — | 5,395 |
| multi-vector | **20/30** | — | 6,508 |

Paired: 1 v7-only, 7 multi-vector-only, 22 ties; two-sided sign p=0.0703.
Context 1.21×.  This passed the targeted gate.

## Full 48-question dev router

| system | correct | context chars |
|---|---|---|
| v7 | 28/48 | 5,340 |
| list-routed multi-vector | **34/48** | 6,036 |

Paired 1/7, p=0.0703, 1.13× context.  The gain is concentrated in list/count
questions, as expected from the mechanism.

## Held-out synthetic test — WITHDRAWN

**Do not interpret this section as evidence against v11.**  The generator had a
systematic speaker-attribution defect, empty evidence, single-sentence facts and
a non-token-matched budget; see `../PHASE_15_BENCHMARK_ERRATUM.md`.  The numbers
below are preserved only as a record of the original, invalid experiment.

`phase15/synth_protocol.json`, 50 questions, generated with seed 20261216,
facts grouped into multi-fact turns and buried in 200-turn histories.

| system | correct | literal coverage | context chars |
|---|---|---|---|
| v7 | **19/50** | 0.423 | 2,311 |
| multi-vector router | 18/50 | 0.473 | 5,715 |

The representation raised literal coverage (+5 points) but lost one answer at
2.47× context.  Because attribution was wrong for half the facts, the experiment
cannot support that conclusion.  The LoCoMo development gain remains
**unconfirmed**, not refuted.  Phase 16 replaces this test with a validated
world-state benchmark.

## Decision

- Keep Genesis v7 as the default deployable architecture.
- Retain multi-vector sentence indexing as a promising but unconfirmed arm for
  list/count questions; do not claim a general improvement.
- Do not open the sealed LongMemEval-S set for this candidate.
- Treat the Phase-15 synthetic result as invalid; use the Phase-16 world-state
  benchmark for representation mechanism checks.
- The next mechanism must address why extra evidence did not convert into
  reader correctness (longer context, judge strictness, or noisy retrieval).
