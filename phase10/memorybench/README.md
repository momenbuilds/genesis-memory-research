# MemoryBench changes for Phase 10

`supermemory_existing_provider/index.ts` is a **read-only** provider over the
self-hosted Supermemory store populated in Phase 7. It does not post documents:

- `ingest` returns the session ids only and logs `will not be re-ingested`;
- `awaitIndexing` is a no-op;
- `search` maps `conv-26 -> locomo0`, `conv-30 -> locomo1` and calls
  `POST /ns/{namespace}/search` on the running local server.

It reuses `SUPERMEMORY_PROMPTS.formatContext` from
`src/providers/supermemory/prompts.ts`, so the reader sees Supermemory's normal
rendering and the benchmark's unchanged reader/judge prompts.

`registered_files/` holds the post-change copies of the three registration
files (`providers/index.ts`, `types/provider.ts`, `utils/config.ts`) for
inspection against upstream. The only Phase-10 edits in them are the import,
the provider map entry, the `supermemory_existing` name, and the config case
returning `{ apiKey: SUPERMEMORY_API_KEY, baseUrl: SUPERMEMORY_BASE_URL }`.

No document counts changed during the runs (locomo0 19, locomo1 19, locomo2 32).
