# Independent experimental review · Phase 6

**Verdict before held-out results.** The local objective and structured threshold procedure survive inspection under their contracts. Reject any claim of a new general memory algorithm, verified natural-language sufficiency, a model reasoning deficit established by invalid outputs, or a universal efficiency improvement. The held-out run was still active. I did not read its outcomes or make model requests. This review assesses the design, code, development evidence and completed controlled probes.

## 1. What the optimizer certifies

The [recurrence](../phase6/v4.py) agrees with the [specified objective](../mathematics/phase6.tex). After an update only the number selected and trailing run length capped at two affect future gains. Crossing a group boundary or skipping breaks the run. Each complete pair and triple earns its bonus exactly once. Retaining the best prefix for each state is valid. The implementation copies path tuples and uses floating arithmetic. Count selection cost separately from expensive shared ranking. I reproduced the 100 built-in mask comparisons and 600 additional cases including empty inputs, boundary changes, ties, zero budgets, surplus budgets and disabled interactions. Both the value and selected path matched the optimum in value to absolute tolerance 1e−10. This verifies small examples and complements the proof.

Every production weight is positive. The method therefore spends 20 turns whenever available. It does not discover a smallest useful set or adaptively stop, and its objective cannot punish contradictions. Consider two adjacent weights 0.17 and 0.09 followed by 0.15 in another session. At budget two, selecting the pair earns 0.3416 against 0.32 for the two strongest singletons. The bonus wins even if the second session contains a uniquely necessary fact. No learned relation, cross-session conjunction or reader utility was measured by the bonus itself.

The [design](../phase6/design.md) permits testing after a weak feasibility gate. The [candidate records](../phase6/candidate.jsonl) give 9/12 at 3,528.75 mean reader inputs for v4 and 11/12 at 2,511.25 for unary. [Dev controls](../phase6/dev.jsonl) give 11/12 for h10 and turn20. Passing the gate supports a falsification run only. The [oracle records](../phase6/oracle.jsonl) give 12/12 with gold sessions versus 10/12 with marked turns. Those conditions differ in text length and neighboring context. An oracle rescue does not prove which information was causally required.

## 2. Baseline parity and hidden costs

[The frozen selector](../phase6/frozen.py) passes annotation-stripped input to [ranking](../phase6/baselines.py). The [common evaluator](../phase6/common.py) supplies all arms the [same Phase 5 template](../experiments/scripts/lmeval_p5.py), 512 generation limit, temperature zero and the same type-specific binary judge. Distinguish internal annotation use during scoring from deployable selection. The oracle reads annotations intentionally. V4 versus unary is the most diagnostic pair. It changes both window coefficients together, so it cannot establish separate pair and triple effects.

* Whole sessions retain messages in full. Turn prompts clip each message to 1,500 characters. BM25 scores up to 2,000 characters per turn and dense turn ranking uses 1,000. An indexed turn hit could lose the answer span. Whole-session versus turn comparisons change rendering, evidence, input length and retrieval together.
* Every index is constructed for the shared run. A native h10 implementation could avoid the global turn index. Reader input savings alone do not establish lower end-to-end cost. Report output lengths, judge overhead, indexing and cache accounting separately. Aggregate is the union of user turns and ten local top turns, potentially adding fewer than ten. Adaptive uses gaps within the top 20, so it selects 1–19 sessions for a large history. Describe it as a capped adaptation.
* All arms use one judge family. The stricter yes/no validation catches some malformed judgments. It does not remove grader bias. Answer hashes alone cannot support independent textual error adjudication. The [ranker](../src/llm/retrieval.py) sums over an unordered set, which can affect near ties across Python hash seeds. Report saved indices and model/version limits. Pin hash seed or sorted query terms in a future rerun.
* The fixed arm order and caching create operational dependencies. A stopped or interrupted run may preferentially retain leading arms. Show exact completed pairs and missingness per arm. The analysis requires a full grid, so a partial result needs a separately labeled accounting instead of silently dropping incomplete subjects.

## 3. Limits of statistical inference

[Protocol](../phase6/protocol.md) · [freeze](../phase6/freeze.md) · [split](../phase6/split.json) · [prior exposure](../phase6/audit.md) · [analysis](../phase6/analyze.py)

The 48-question sample deliberately balances multi-session and other question types. Its target is this stress mix. Questions are QA-unused under the archived exclusions but retrieval annotations have been examined. Histories overlap with previously evaluated data. The planned index 373 exclusion is a sensitivity check. It cannot eliminate reuse.

1. Report wins, losses, ties, point difference and paired interval. Apply the promised Bonferroni correction to both primary sign probabilities using min(1, 2p). The reviewed analysis saved raw sign probabilities. A two-sided test of equality does not test the −5-point margin. Keep the original interval-based feasibility rule, distinguish the input-reduction path from superiority, and reserve attribution for improvement over unary. No post-hoc choice of interval or ablation.
2. The paired bootstrap pools both strata. A stratified sensitivity analysis could preserve the fixed 24+24 mix. The component bootstrap cannot identify an interval from a single shared-history component. The sign test also relies on exchangeability and independent directions among discordant questions. Treat the intervals as nominal. Agreement on every sampled pair makes the empirical bootstrap degenerate. For illustration, even zero losses among 48 independent pairs permits a one-sided 95% upper loss probability of 1 − 0.05^(1/48), about 6.05%. A zero-width bootstrap does not establish equivalence within five points.
3. Clarify whether an input ratio is the ratio of sums, as implemented, or an average of question-level ratios. A few long sessions can dominate the former. Per-arm Wilson intervals are descriptive and do not test paired effects. Abstention is an overlapping subgroup. Report denominators for marked-turn and session coverage because rows without applicable labels drop out. The same evidence scope cannot be inferred from both metrics.

## 4. Closed schema and model execution

[Protocol](../phase6/closed_protocol.md) · [engine](../phase6/engine.py) · [enumerator](../phase6/closed.py) · [raw](../phase6/closed.jsonl)

I regenerated all 200 stored closed rows and checked the reference against the enumerated assignments. The extrema are attainable under Cartesian-product domains, reliable resolved values and exhaustive keys. The comparison is intentionally favorable to a program implementing the specification. In 157 resolved cases revision-last is also correct on all 157. Arrival-last gets 143 right and 14 wrong. Raw sum gets 98 right and 59 wrong. On the remaining 43 unresolved cases all three compulsory-answer baselines assert an answer where worlds disagree. Unsafe does not mean definitely false. The program adds a justified abstention capability. Its refusal on open inventories is conservative policy. The check does not establish that every open-inventory answer is undecidable. Duplicate source IDs can still be repeated in the trace, although quantities collapse. No extraction, trust estimation or general-purpose query planning was tested.

[Operation protocol](../phase6/operation_protocol.md) · [parser](../phase6/operation.py) · [raw](../phase6/operation.jsonl)

I regenerated all 40 references. Exactly 21 responses finish normally, parse and match. All 19 failures are invalid outputs at the 512-token limit. Thus 21/40 is the end-to-end exact score under these instructions and cap. No wrong valid label was observed. Conditional success among completed cases is selected by completion, so it cannot establish perfect arithmetic. The parser searches for a terminal FINAL marker without enforcing a start-of-line anchor. No saved response text permits checking borderline matches independently. The requested [label-only sensitivity](../phase6/short_protocol.md) uses fresh seeds. A difference there cannot isolate a prompt effect because the inputs changed. Keep the original result intact.

## Offline checks used for this review

Run from genesis. This reads only completed controlled records and uses no provider.

```python
from phase6.closed import test, brute
from phase6.v4 import solve
import itertools, json, random
for seed in range(100):
    brute(seed)
rng = random.Random(613)
for _ in range(300):
    n = rng.randrange(10)
    g = [rng.randrange(3) for _ in range(n)]
    w = [rng.randrange(7) for _ in range(n)]
    b = rng.randrange(n + 2)
    for links in (True, False):
        score, path = solve(range(n), g, w, b, links)
        def value(x):
            v = sum(w[i] for i in x)
            if links:
                for j in x:
                    if j-1 in x and g[j] == g[j-1]:
                        v += .48 * max(w[j], w[j-1])
                        if j-2 in x and g[j] == g[j-2]:
                            v += .30 * max(w[j], w[j-2])
            return v
        best = max(value(set(x)) for k in range(b+1)
                   for x in itertools.combinations(range(n), k))
        assert abs(score-best) < 1e-10 and abs(value(set(path))-best) < 1e-10
closed = list(map(json.loads, open("phase6/closed.jsonl")))
assert len(closed) == 200
for i, row in enumerate(closed, 16000):
    assert json.loads(json.dumps(test(i))) == row
probe = list(map(json.loads, open("phase6/operation.jsonl")))
assert sorted(r["seed"] for r in probe) == list(range(16200, 16240))
for row in probe:
    target = test(row["seed"])["answers"]["engine"]
    assert {None:"UNKNOWN", True:"YES", False:"NO"}[target] == row["reference"]
    assert row["ok"] == int(row["pred"] == row["reference"])
```
