# What a read costs

Let t be records, K candidate rules, L fetched suffix records and q questions. Counts below are arithmetic operations excluding allocation, integer growth and optional forward GCD normalization. The log costs tK entries. An emission fits one bit per rule at a known two-valued scale. Compact JSON in the edit study includes punctuation. Python memory and durable I/O are unmeasured.

|Method|Build or update|Query time|Working numbers beyond log|
|---|---|---|---|
|Warm|O(K) arithmetic per row|O(K)|K, log unnecessary if no revisions|
|Cold once|append O(K)|O(K(t+q)) for a batch|O(K)|
|Basic|append O(K)|O(K(L+1)) per query|O(K)|
|Full bounds|append O(K)|O(Kt(L+1)), worst O(Kt²)|O(K)|
|One-step bounds|append O(K)|O(K(L+1))|O(K)|
|Every b rows|as warm plus copies|O(K(a+b+q)) after edit of age a|O(Kt/b) stored checkpoints|
|Batch majority|as basic|O(Kw+q) on hit, plus ordinary memoized fallback on miss, width w|O(K) plus buffered rows, answer map and output|

Each step multiplies a maximum magnitude by at most KrR in integer units. After L rows its bit length is at most 1 + L times the ceiling of log base two of KrR, plus one projection. With one-word multipliers a conservative backward sum is quadratic in L in bit work. Exact forward GCD and normalization add cost. A float state has bounded width but can break exact ties. The floating control is a practical comparator, without a proof of exactness.

The lazy edit strategy checks its limit between questions. Immediately before crossing it has read at most t−1 rows, and one question can use t. A subsequent replay adds t, yielding at most 3t−1. Counting distinct rows in a common cache changes this metric. See [edits](../results/raw/edits.jsonl) and [batch](../results/raw/batch.jsonl). The scripts time Python code under concurrent load. Cache creation, serialization and individual queries are distinct costs.
