# Phase 7 coding experiment | frozen before generation or scoring

## Question

Can an agent apply earlier successful fixes to new Python components after dependency changes and abandon them on requirement revisions? Does storing runnable regression checks improve on an equally version-aware decision file? This is a scripted, finite patch search. No models, paid services, downloaded code or user repositories.

## Worlds

Use 32 independent worlds (seeds 71000 through 71031), each with four isolated temporary Python repositories A–D that share organizational policy. Eight visits in order A B A C B D C A. Two new modules per visit per family, three families (retry delay, identifier construction and page limits). Total 48 patches per world and arm. Different names and calibration offsets per task. Four alternative conventions per family, selected uniformly at start. At visit 4 (zero based), change retry and identifier, and at visit 6 change page limits, drawing a different convention. Provide revision numbers and deprecation notices to every arm without revealing the correct new conventions. Replay delayed obsolete successful decisions carrying original revision after the first post-change attempt for each affected family. Alternate installed dependency interfaces at visits 2 and 5. All agents know how to bind either API from the visible lockfile. Old adapter syntax should fail when run on the other version. Dependency change measures transfer under a supplied adapter and does not test discovery of arbitrary new APIs.

Agent has two submissions per task, one bit of acceptance per submission and no hidden expected values. Every submission writes and imports a generated Python file and runs executable acceptance tests against an independent specification. Rejected files are rolled back. Accepted components can supply visible behavior examples by calling the actual code on three public probes. The task order, version schedule, ground truths and shuffled candidate order are shared across arms. Memory is persisted on disk between sessions. All data are synthetic. Only aggregate results, action traces and reproduction code retained.

## Policies and budget

1. Empty memory with common shuffled fallback.
2. Recency file, read the last four attempts and reuse the latest compatible family success.
3. BM25 over all recorded attempts, top four, using task family, repository and revision terms. Reuse the first same-family success.
4. Utility baseline, rank candidate IDs by Laplace-smoothed pass rates over family attempts. Inspired by experience utility ranking. No claim of reproducing an existing agent.
5. Strong decision file, exact family and revision lookup, promote successful candidate IDs and demote known failures.
6. Executable checks, replay the latest same-revision successful behavior on each current candidate and demote known failures.
7. Checks ignoring revision, retaining the failure rule for the current revision.
8. Checks without failed-attempt memory.

All policies receive the same patch library, visible issue and dependency binding. Behavioral checks have extra local CPU cost and no additional feedback. No system can read hidden acceptance fixtures while ranking. No existing model-backed system is invoked. The stronger file variant is intended to falsify an executable-memory advantage.

## Analysis

Primary outcome paired world mean task completion difference between full executable and strong file. Require a gain of at least five percentage points with a 95% paired percentile bootstrap lower endpoint above zero (5,000 draws, seed 70071). A tie fails. Secondary summaries descriptive only. Report initial attempt success, total submissions, attempts repeating an earlier rejection within unchanged family and revision, first module after each policy switch, second module after switch, transfer to each previously unseen repository (first module per family on B C D), stable tasks, and dependency-change visits. These subsets can overlap. Use per-task word/punctuation counts for rendered issue, memory records consulted, returned code and test result, separate scan bytes and measured elapsed time (local environment only). Report executable probe overhead separately. World and method order pre-shuffled for timing. Fixed stop at 32 worlds or 150 seconds wall time, report partial worlds separately on timeout. No tuning on outcomes.
