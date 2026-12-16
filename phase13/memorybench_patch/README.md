# MemoryBench patch used by Phase 13

The benchmark checkout is a sibling external clone, not vendored here.  These
files reproduce the Phase-13 arms.  Copy into the checkout:

- `genesis8_index.ts` → `src/providers/genesis8/index.ts`
- `genesis9_index.ts` → `src/providers/genesis9/index.ts`
- `genesis7_search.ts` → `src/providers/genesis7/search.ts` (adds
  `coverageSearch`; also change `openai`/`searchEngine` to `protected`)
- `src/types/provider.ts`: add `"genesis8" | "genesis9"` to `ProviderName`
- `src/providers/index.ts`: import and register `genesis8`, `genesis9`
- `src/utils/config.ts`: add `genesis8`/`genesis9` cases returning
  `config.openaiApiKey`
- `src/providers/supermemory_existing/index.ts`: add `"conv-41": "locomo2"`
  to `NAMESPACE_BY_SAMPLE`

No API keys are stored here; the harness reads `OPENAI_API_KEY`,
`SUPERMEMORY_API_KEY` and `OPENAI_BASE_URL` from the environment.
