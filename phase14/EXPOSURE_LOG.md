# Data exposure log (Phase 14)

All LoCoMo conversations (conv-26/30/41/42/43/44/47/48/49/50) have been used
in Phases 10–13, and the frozen six (43/44/47/48/49/50) were inspected during
the Phase-13 failure audit.  **No LoCoMo conversation remains untouched.**  Any
LoCoMo use in Phase 14 is development, never final confirmation.

| data | prior use | Phase-14 status |
|---|---|---|
| LoCoMo conv-26/30 | Phase 10 dev/reserved | exposed development |
| LoCoMo conv-41 | Phase 12 store, Phase 13 dev | exposed development |
| LoCoMo conv-42 | Phase 12 independent | exposed development |
| LoCoMo conv-43/44/47/48/49/50 | Phase 13 frozen + audit | frozen record preserved; diagnostic only |
| LongMemEval-S indices 0–19 | Phase 3–5 | excluded |
| LongMemEval-S indices in `phase6/split.json` dev/test (72) | Phase 6 | excluded |
| LongMemEval-S 300 other eligible indices | no generated-answer evaluation; 283 have retrieval scores, 17 abstention enumeration; histories shared with prior 180 | **60 sealed independent indices** (`independent_protocol.json`), 240 remain for future |

The sealed independent set was chosen by type before any Phase-14 model run.
Its answers must not be read or used for development.  If the candidate fails
the precommit, the set stays sealed for a future candidate.
