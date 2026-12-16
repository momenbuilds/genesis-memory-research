# Coding-agent inference cost (separate from experimental ledger)

The experimental ledger (`src/llm/cache.py`) records only benchmark, proxy and
embedding calls made by the research pipeline. OpenCode/agent inference is not
routed through that proxy and must not be counted against the $19.6995
experimental cap.

- OpenCode 1.18.35, model `explabs/deepseek-v4.1-flash-1017`.
- This session's agent cost is not exposed to the ledger. If the provider
  bills it, reconcile it from the provider dashboard separately.
- The 128k context limit and auto-compaction were configured to reduce agent
  token use; no research result depends on agent-side caching.

## Phase 14

Phase-14 experimental spend was $0.1859. Agent inference for the Phase-14
session is **not** included and is not treated as zero. If the provider bills
it, subtract it from the owner's authorized budget separately; do not add it to
the experimental $19.6995 cap.
