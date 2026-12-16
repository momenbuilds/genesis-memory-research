# Source-grounded fact extraction pilot

Model: `claude-haiku-5.5`, 25 multi-sentence world-benchmark turns, one request
per turn.  Prompt requires subject, predicate, object, speaker, time, negation,
modality and a source quote; output is JSON only.

| metric | result |
|---|---|
| object recall (gold values) | **1.00** |
| speaker accuracy | **1.00** |
| hallucinated object values | 1/100+ (a duplicate "visit to oslo", not a new fact) |
| spend | $0.008 |

The synthetic text is simple and templated; this is a pipeline validation, not
a claim about messy real conversations.  The extractor is not yet validated on
LoCoMo at scale, and extraction cost is ingestion-time.

## Entity-predicate index

`phase16/fact_index.py` maps `(entity, predicate)` to records and answers
enumerations with validity/modality filters and source turn IDs.  On 8 modes ×
40 frozen eval questions it returns the executable gold answer **320/320** when
given the correct world facts.  This is an oracle upper bound: the index is only
as good as extraction, attribution and temporal fields.
