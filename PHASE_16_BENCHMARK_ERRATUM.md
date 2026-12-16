# Erratum: Phase-16 world benchmark budget and oracle-evaluation defects

The world-state benchmark's fact world and validation are retained.  Two
evaluation defects invalidate specific Phase-16 conclusions; the original
records are preserved.

## Preserved hashes

| file | SHA-256 |
|---|---|
| `phase16/evaluate_world.py` | `8ecce5ecc3e19476572f0600f25862c339391644723985fd681ebff1edac27c0` |
| `phase16/results/world_eval_frozen.json` | `80d9badcf681cea1ab58fc67fe1e7734230da85790db60adaa412859b6fd1862` |
| `phase16/data/world_eval.json` | `b0c82e8fdb07aa41309425f8062803be29ba8be2f73599bc10d20fd3fb6f642e` |
| `phase16/PRECOMMIT.md` | `39cf45f682a1f6bb8b8ad3748ab6356ad54c7969dee334811b3abd00fcd91234` |

## 1. Context-budget violation

`evaluate_world.py` selected sentences under a 300-word budget, then added
their parent turns without rechecking the budget.  The sentence arm therefore
received more source context than the turn arm (e.g. E: 342 vs 294 words).

Reimplementation `phase17/corrected_eval.py` ranks sentences, deduplicates
parent turns, and enforces the 300-word limit **after** reconstruction:

| mode | turn support | sentence support | turn words | sentence words |
|---|---|---|---|---|
| A | 0.917 | 0.917 | 299.0 | 299.0 |
| B | 0.900 | 0.900 | 295.0 | 295.0 |
| C | 0.900 | 0.900 | 294.1 | 294.1 |
| D | 0.900 | 0.900 | 298.6 | 298.6 |
| E | 0.887 | 0.887 | 293.6 | 293.6 |
| F | 0.912 | 0.912 | 296.4 | 296.4 |
| G | 0.917 | 0.917 | 299.0 | 299.0 |
| H | 0.917 | 0.917 | 299.0 | 299.0 |

The claimed sentence-decomposition gain disappears under the corrected
budget.  This is a **lexical BM25** result.  It does not establish that neural
multi-vector retrieval (v11) fails; the LoCoMo equal-token ablation is a
separate experiment.

## 2. Fact-index evaluation bypasses the implementation

`phase16/evaluate_fact_index.py` imported `FactIndex` but filtered the world
facts manually.  Its 320/320 result measures oracle query consistency, not the
index implementation and not end-to-end memory.  It also counts 40 underlying
queries repeated across eight representations as 320 observations.

`phase17/factindex_eval.py` executes `FactIndex.values/query`, verifies
provenance for every non-empty answer, and reports unique-query and
repeated-representation results separately.

## 3. Other benchmark discrepancies

- Eight representations share one underlying world; they are not independent
  samples.  Report unique queries (40) and do not treat modes as replications.
- Aliases are supplied in questions; alias recovery is not tested.
- Phase-16 extraction used object substring recall, not full tuple accuracy.
- `PRECOMMIT.md` mentioned eval seed 1602; the protocol actually uses 1605
  (subsequently 1605; see `phase16/results/world_protocol.json`).
- Temporal/attribution/negation counterfactuals mutated latent facts; rendered
  source semantics were not always exercised.

## Consequence

Phase-16 "sentence mechanism validated" is withdrawn.  The corrected result is
a null result for lexical sentence indexing at matched budget.  The v11
LoCoMo development signal remains unconfirmed but not refuted.  Phase 17 builds
the actual end-to-end system and evaluates extraction and index APIs directly.
