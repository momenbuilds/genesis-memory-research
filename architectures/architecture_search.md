# Search, before development
Unit is a logged decision, with a binary label after action. For a tractable test each input exposes votes of K candidate procedures. Want new decisions under drift and replay after an interruption or policy change. An explicit vote dictionary is a formidable assumption. No inference about general language yet.

|ID|stored form and update|read, aim and compilation|consolidation, forgetting, verification|cost in K rules and t records|failure and cheapest refutation|
|---|---|---|---|---|---|
|A|K discounted action advantages, decay then add signed correctness|use best recent procedure to maximize estimated reward|pool successes and failures, decay, compare next label|K time and space|brittle hard switching, try sudden drift|
|B|hierarchy of per-feature label counts and global counts|use majority at exact pattern, expand to parent on miss|lossy histograms, never expire, check errors on rare keys|O(1) packed key, O(2^K) bins|sparse patterns, drift|
|C|distribution over switching rules|predict weighted vote and update by evidence|mix with uniform, audit calibration|K time and space streaming|wrong dynamics, try stationary and out of class|
|D|one distilled executable rule from cumulative error|apply empirical best rule to unfamiliar IDs|all traces folded into scores, replace on overtaking|K time and space|past overwhelms changes|
|E|raw examples, query-specific ordered context|select nearest patterns under Hamming distance, break ties by recency, vote under eight-record cap|truncate on read only, compare with last eight|O(t K) scan for constant cap, O(t K) storage|similarity can cross rule epochs|
|F|log of likelihood operators, no learned index|propagate a task's action difference backwards, stop when insensitive to prefix|discard prefix for this read only, compare against C|O(K L) arithmetic per cold read of L rows, O(K) working numbers plus log|short histories, weak evidence, warm cache|

A and D estimate policy performance on full feedback. B tests exact-key compression. E tests a minimal compiler. C and F intentionally share a model to isolate access. F has no semantic retrieval. Compare using accuracy, history reads and time separately. Eliminate mechanisms dominated for a declared use, retain negative controls. No combination until dev measurements. Deterministic grid over a few hazards and windows suffices, no surrogate fit. No optimal architecture claim.
