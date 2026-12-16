# Genesis v10 — query-conditioned memory compiler (Phase 14)

Status: **implemented, offline-tested, paid stage not advanced**. The
precommitted coverage gate failed, so v10 is not the default system.

## Motivation

v7 applies dense top-20 to every question. Frozen-six errors showed that
list/count questions need more evidence than point questions, while temporal
questions need date anchoring rather than more context. v10 routes a query to
one of four acquisition operations.

## Router (deterministic, no LLM call)

| route | trigger | operation |
|---|---|---|
| enumeration | `how many`, or `what/which` + list cue | entity/predicate turn selection with novelty greedy under a character cap |
| temporal | `when`, `what date/year/month`, `how long`, `how many days/weeks` | dense top-15 + dated neighbours sharing an entity, sorted by date |
| composition | conjunction/`both`/`before`/`after` with ≥2 content parts | subquery decomposition + reciprocal-rank fusion (RRF) |
| point | fallback | dense top-20 (v7) |

Confidence is a rule strength, not a calibrated probability. Low confidence
falls back to point lookup. The router is evaluated for classification errors
only; an oracle router is a diagnostic and never deployable.

## Operations

- **Point lookup:** dense top-k over `[date] speaker: text` turns.
- **Enumeration:** candidates = dense top-20 ∪ BM25 top-60; greedy selection
  maximising new content words + query overlap + entity hits, capped by
  characters. Turns, not facts, are selected; provenance is the turn id.
- **Temporal:** dense evidence plus adjacent dated turns that share an entity;
  output ordered by date. Relative expressions are resolved in the reader
  prompt, not fabricated by the retriever.
- **Composition:** rule-based subqueries, hybrid retrieval per subquery, RRF
  merge. This is ordinary query decomposition, not a novelty claim.
- **Entity resolution:** exact speaker/proper-noun matching only; no alias
  database or learned linker. Inferred answers are not separated from explicit
  memories in this version.

## What was measured

Offline (48 exposed dev questions, local encoder, free): v7 item coverage
0.449; v10 0.448 at 1.45× context; fixed top-60 0.519 at 2.9× context; RRF
0.423; MMR 0.448. The gate required +10 points at ≤1.5× context: **failed**.

## Why it failed

1. Selecting turns by lexical novelty does not recover answer items that are
   never retrieved by dense or BM25 candidates.
2. The character cap binds before the candidate pool is exhausted; the
   enumeration operation behaves like a diversified top-k.
3. The router sends many multi-hop questions to composition, which splits them
   into fragments that individually retrieve worse evidence.
4. Gold answer items are not the same objects as turns; without event/fact
   extraction, item coverage cannot be optimised directly.

The implementation is retained as a negative result and a testbed for a
future fact-level index. It is not wired into the headline harness because the
cheap gate failed before paid evaluation.
