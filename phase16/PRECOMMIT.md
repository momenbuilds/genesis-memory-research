# Phase-16 precommit

## Benchmark integrity

The Phase-15 synthetic benchmark is invalid (`PHASE_15_BENCHMARK_ERRATUM.md`).
The world-state benchmark is generated from explicit facts; every answer is
computed by an executable query and every support turn is checked for speaker
attribution.  Dev seed 1601, frozen evaluation seed 1602.  No paid evaluation
is allowed until validation errors are zero and the hashes are recorded.

Frozen files: `data/world_dev.json`, `data/world_eval.json`; hashes in
`results/world_protocol.json`.

## Representation mechanism gate (deterministic)

Compare turn, sentence and fact-index retrieval at an equal 300-word context
budget on the frozen eval seed.  Sentence decomposition must improve support
coverage in at least the multi-sentence variants (B, E, F); fact-index must
reach ≥0.95 support coverage at ≤25% of the turn context.  These are mechanism
checks, not reader claims.

## v11 ablation (Stage B, max $0.40)

The Phase-15 development gain was 14→20/30 at 1.21× context.  Equal-character
controls:

- v11-equal: multi-vector ranking, context capped to exactly v7's characters
  per question.
- v7-expanded: turn ranking, context expanded to v11's characters.

If the v11 gain disappears under equal context, attribute it to extra context,
not multiple embeddings.  Continue only if v11-equal beats v7 by ≥2/30 and the
paired sign test is ≤0.20; otherwise do not advance v11.
