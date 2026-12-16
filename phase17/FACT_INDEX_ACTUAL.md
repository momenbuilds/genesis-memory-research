# Actual FactIndex evaluation

`phase17/factindex_eval.py` calls `FactIndex.values`, `query_events`,
`query` and `sources` directly, not a manual gold filter.  It uses the frozen
world eval with the correct records to test the API and provenance.

| metric | result |
|---|---|
| repeated queries (8 modes × 40) | 320/320 exact |
| underlying unique queries | 40/40 exact |
| provenance returned and source value present | 320/320 |
| missing provenance | 0 |

This is an oracle-backed index evaluation: records are correct world facts.
It establishes that the index API enumerates, filters validity/modality,
resolves supplied aliases and returns source IDs.  It does **not** establish
extraction quality or end-to-end memory; real extraction above is far weaker.
The 320 repeated queries are not 320 independent observations.
