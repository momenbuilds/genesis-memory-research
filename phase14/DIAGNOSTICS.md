# Phase-14 reader and local-embedding diagnostics

Precommitted in `diagnostic_protocol.json`; conv-41 is exposed development
data. These are diagnostics, not competitive headline results.

## Stronger-reader diagnostic (first 20 dev questions)

| reader | actual v7 context | oracle gold turns |
|---|---|---|
| deepseek-v4.1-flash-1214-uncensored | 15/20 | 14/20 |
| claude-haiku-5.5 | **16/20** | 14/20 |

The stronger and cheaper Haiku reader gains one question on actual context; the
oracle gold-turn context does not improve either reader. The oracle is a
diagnostic with minimal context, not a full session, so this does not prove
reader saturation. It does show that swapping in a stronger reader is not the
main lever at this sample size.

## Local BGE-base answer accuracy (60 conv-41 dev questions)

| retrieval | correct | context tokens | query latency |
|---|---|---|---|
| remote `text-embedding-3-small` v7 (existing run) | **44/60** | 1,635 | ~1,070 ms search |
| local BGE-base top-20, same reader/judge/format | **35/60** | ~3,261 chars (~820 tokens) | ~11 ms embedding |

Local BGE-base loses 9 questions (15 points) at this sample size. The latency
gain is real at retrieval time but does not translate into a system-level 100×
speedup: reader latency dominates, and accuracy regresses. Not adopted as a
replacement. A local-first/remote-fallback design remains an untested option;
it would need its own precommit and tail-latency measurement.

Raw: `results/diagnostics.json` (per-question rows and spend).
