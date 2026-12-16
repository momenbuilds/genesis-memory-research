# Phase-16 claims register

| id | claim | evidence | status |
|---|---|---|---|
| C22 | Phase-15 synthetic benchmark is invalid for v11 | speaker attribution bug, empty evidence, single-sentence facts, budget mismatch | verified erratum |
| C23 | v11 gain is entirely due to larger context | equal-character v11 18/30 vs v7 14/30 | rejected |
| C24 | v11 is confirmed on an independent benchmark | no valid independent confirmation yet | forbidden claim |
| C25 | sentence decomposition helps when facts span sentence boundaries | corrected budget: sentence = turn | **INVALID (budget defect)** |
| C26 | entity-predicate index can enumerate all matching facts | 320/320 manual oracle filter, not API | **oracle-only; re-evaluated Phase 17** |
| C27 | extraction on synthetic text is perfect | recall/speaker 1.00, one duplicate object | pipeline only |
| C28 | v7 remains strongest validated default | independent reader confirmation absent | verified |
| C29 | sealed LongMemEval-S was opened | not opened | verified negative |
| C30 | top-k independence or $p^m$ is a fact about dense retrieval | dependent selections; only expectations add | forbidden claim |
