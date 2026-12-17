# final evaluation MemoryBench patch record

The sibling `../memorybench` checkout (upstream commit `5d50af4` plus Genesis
commits `8a6f42f` provider registration and `fc4a6dd` checkpoint array dedupe)
is not vendored in this archive.  Files here reproduce the final evaluation changes:

- `memorybench.patch` — git diff against `fc4a6dd` for the checkpoint
  coalescing/compact/atomic changes, the `genesis_facts` per-session filtering
  fix, and the ten-namespace `supermemory_existing` map.
- `checkpoint.ts`, `genesis_facts_index.ts`, `supermemory_existing_index.ts` —
  resulting source snapshots.
- `verify_checkpoint.ts` — checkpoint round-trip/legacy/crash/error/coalescing
  test (adjust the import path to a MemoryBench checkout; run with `bun`).

Checkpoint test result at freeze: 100 rapid saves coalesced to 2 writes;
legacy pretty JSON loaded; leftover `.tmp` did not corrupt load; write error
surfaced via `flush()` and subsequent save recovered; all checks passed.
