# Phase 12 MemoryBench records

- `runs/mb-p12-conv42-hybrid/report_summary.json`: compact hybrid baseline on
  the 20 precommitted conv-42 questions.
- `runs/mb-p12-conv42-rag/report_summary.json`: standard RAG baseline.
- The v7 conv-42 report is archived under `phase11/memorybench/runs/`.
- The differential genesis7 provider with the persistent embedding cache is
  archived under `phase11/memorybench/genesis7_provider/`; Phase 12 uses it
  unchanged.

No document was re-ingested into Supermemory in Phase 12.  Its existing DB
covers conv-26/30/41, not conv-42; no Supermemory arm was run on conv-42.
