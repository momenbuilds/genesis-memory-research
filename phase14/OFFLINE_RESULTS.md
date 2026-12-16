# Phase-14 offline coverage diagnostic (free)

Data: `dev_protocol.json`, 48 questions across conv-26/30/41/42 (37 list/count,
8 temporal, 3 single-hop). Exposed development data; not confirmation.
Encoder: local bge-small ONNX (same for all arms). Retrieval logic otherwise
matches the systems.

| arm | gold-item coverage | full evidence turns | mean context chars |
|---|---|---|---|
| v7 dense top-20 | **0.449** | 0.479 | 3,138 |
| dense top-60 | **0.519** | 0.625 | 9,237 |
| RRF decomposition | 0.423 | 0.458 | 3,130 |
| MMR (top-60 → 20) | 0.448 | 0.458 | 3,125 |
| v10 router compiler | 0.448 | 0.458 | 4,540 |

v10 vs v7: −0.1 points, 1.45× context. Fixed top-60 gains 7.0 points but at
2.9× context. The precommitted gate required +10 points at ≤1.5× context; it
failed on both margins. RRF and MMR did not help at matched context.

## Decision

Stop the v10 paid stage. Keep Genesis v7. Do not open the sealed LongMemEval
set for this candidate. The failure is informative: entity/predicate-conditioned
selection without reliable item extraction does not beat fixed top-k, and fixed
top-k mainly buys coverage by spending context. Coverage is a real bottleneck,
but the cheap compiler tested here is not the solution.

Raw: `results/offline_diag.json`; implementation:
`v10/memory_compiler.py`.
