# Phase 11 MemoryBench changes

`genesis7_provider/index.ts` adds a persistent, SHA-256-keyed embedding cache
(`GENESIS_EMBED_CACHE`, default `../.genesis-cache/embed-cache`) and reduces the
embedding batch size to 16.  This made retries and repeated runs cheap and fixed
the ingest-timeout failure of the first conv-42 attempt.  The retrieval
algorithm is unchanged: dense-only turn retrieval, top-30, compact context.

The phase-10 read-only `supermemory_existing` provider is archived under
`phase10/memorybench/`.  The full successful conv-42 run is in
`phase11/memorybench/runs/mb-p11-indep-conv42b/report_summary.json`; the failed
first attempt and the aborted RAG baseline are preserved as logs only.
