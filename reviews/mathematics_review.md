# Independent mathematical review of bounded replay and edits

**Verdict.** Accept the shortest contiguous suffix statement for the full rectangular algorithm under the conditions below. Reject priority for the main recurrence. Reject shortest suffix under the actual paired alphabet. Reject the proposed performance threshold in [protocol 05](../experiments/protocols/05_bounds.md). I worked on the literature review and did not design the replay algorithms. This is a second mathematical pass after the [initial critique](adversarial_review.md).

## Why the rectangular certificate works

Assume K positive in dimension, uniform initial weights, binary query votes, reset denominator r an integer at least one, positive likelihoods in [1,R] with finite R at least one and exact arithmetic. Each unobserved likelihood can vary independently over time and across experts. Independence here means a Cartesian uncertainty set. No probabilistic independence of sources is required to quantify over that set. Assume the reader knows only the schema, parameters, length, query and fetched suffix. No checkpoints, hashes encoding constraints or access to a prefix summary.

The [forward implementation](../src/memory/filter.py) multiplies a column of integer weights by a positive diagonal and then by \(T=K(r-1)I+\mathbf1\mathbf1^\top\). Discarding a common positive divisor preserves the sign of the final score. Work throughout with unnormalized products. The sign of the inner product against \(2v-\mathbf1\), with v the binary query, determines the action. Zero chooses 1. Since T is symmetric, its reverse operator applies T first and then the diagonal. A more general transition must use its transpose.

Fix a read suffix. The reverse vector d just before an unknown diagonal is known. Its componentwise minimum over that diagonal is \(m_i=\min(d_i,Rd_i)\). The maximum is \(M_i=\max(d_i,Rd_i)\). All components of m are achieved **simultaneously** by choosing the favorable endpoint for each coordinate. M uses its own endpoint choices. T preserves coordinatewise order, so the two attainable vectors remain lower and upper extrema after T. At the next unknown diagonal, multiplication by any fixed positive diagonal preserves order. The endpoint argument applies to each extremizer independently. Induction therefore gives two attainable extremizers over the entire prefix. Summing at the uniform boundary preserves both extrema. This argument avoids the common error of treating arbitrary interval bounds as jointly attainable.

For complete extrema L and U, every continuation chooses 1 precisely when \(L\ge0\) and every continuation chooses 0 precisely when \(U<0\). Otherwise both decisions have witnesses at vertices of the box. Hence scanning suffix lengths in order and stopping on the first certified length yields the shortest contiguous suffix under the stated information restriction. This says nothing about arbitrary subsets, posterior calibration, or a warm filter.

[bounded.py](../src/context/bounded.py) short-circuits if the lower vector is nonnegative or the upper one strictly negative. Further positive diagonals and nonnegative transitions preserve these tests. Intermediate returns give **sign tests**, not necessarily numerical score bounds. For instance, with d=(1,1), two unread rows, r=1 and R=2, the routine can return (2,4) while the all-twos unnormalized score is 16. With a depth cap, mixed signs trigger additional real reads, so fidelity survives and minimality need not. The code does not enforce the input contract. In particular a cap below the actual row maximum can invalidate a certificate. A full scan of n rows can require \(O(Kn^2)\) arithmetic operations for repeated lookahead and \(O(K)\) live integers beyond the log. Intermediate bit lengths can grow by order \(\log_2(KrR)\) per row.

## Prior work

[De Bock, *Credal Networks under Epistemic Irrelevance*, Example 9, equations 31–33](https://arxiv.org/pdf/1701.08661#page=25) already propagates signed functions backward with sign-dependent lower or upper observation probabilities and transition expectations. Rescale each independent likelihood by 1/R and use a precise transition \(T/(Kr)\). Each scaled entry can be realized as the probability of the observed outcome of a binary observation, with its complement assigned the remainder. The scaling is common to all paths and preserves the sign. The lower recurrence follows directly, and applying it to the negated payoff gives the upper recurrence. [Example 14](https://arxiv.org/pdf/1701.08661#page=34) discusses conditional inference. A binary decision at threshold zero needs only the sign because every likelihood is positive.

[De Bock and de Cooman, *An efficient algorithm for estimating state sequences in imprecise hidden Markov models*](https://arxiv.org/pdf/1210.1791#page=8) also use sign comparisons of joint quantities and backward recursion (§6.1). Their output is a set of maximal hidden paths. Here the output is one terminal action. These selective reads establish substantial precedent. They leave open whether the same read-stopping application has previously appeared. The minimality statement is an immediate consequence of the exact range in this restricted access model.

## Counterexample and independent verification

Running the first block from the repository root gave 26,244 rectangular cases including interior likelihood 2. All exact lengths matched a suffix-group oracle using independent forward arithmetic. The one-step variant matched the action and never used fewer reads than that oracle. The final checks give a paired-alphabet counterexample at the same K, R and reset used in the main 9:1 setting, with a five-row log. All 16 paired completions of the four-row suffix choose 0. Both outcomes are possible for the three-row suffix, giving paired minimum 4. The 256 unrestricted endpoint completions yield both outcomes even with four rows known, giving rectangular minimum 5. The generator imposes the [paired relation](../benchmarks/generators/stream.py) through complementary votes.

```sh
python3 -B - <<'PY'
from itertools import product
from src.context.bounded import bounded
def act(log,v,r):
    p=[1]*len(v)
    for row in log:
        z=[a*b for a,b in zip(p,row)]
        p=[sum(z)+len(v)*(r-1)*a for a in z]
    return int(sum(a for a,b in zip(p,v) if b)*2>=sum(p))
count=0
for k,n in [(3,2),(2,3)]:
    logs=list(product(product((1,2,3),repeat=k),repeat=n))
    for v,r in product(product((0,1),repeat=k),(1,2,32)):
        choices={}
        for log in logs:
            for j in range(n+1):
                choices.setdefault(log[j:],set()).add(act(log,v,r))
        for log in logs:
            optimum=min(n-j for j in range(n+1) if len(choices[log[j:]])==1)
            a=act(log,v,r)
            assert bounded(log,v,3,r)==(a,optimum)
            y,d=bounded(log,v,3,r,depth=1)
            assert y==a and d>=optimum
            count+=1
print(count)
v=(1,)*4+(0,)*4
tail=((9,1,9,9,1,9,1,1),(9,1,1,1,1,9,9,9),
      (1,9,9,1,9,1,1,9),(1,9,1,1,9,1,9,9))
P=[x+tuple(10-a for a in x) for x in product((1,9),repeat=4)]
assert {act((x,)+tail,v,32) for x in P}=={0}
assert {act((x,)+tail,v,32) for x in product((1,9),repeat=8)}=={0,1}
assert bounded((P[0],)+tail,v,9)==(0,5)
print([len({act(x+tail[j:],v,32) for x in product(P,repeat=j+1)}) for j in (0,1)])
PY
```

The seven tests present during review also passed with **python3 -B -m unittest discover -s tests -v**. The [original bounded test](../tests/test_bounds.py) covers two experts at endpoint likelihoods.

## Experimental cross-checks

Using [bounds records](../results/raw/bounds.jsonl), the ratio of summed reads to the v2 total at cap 9 implies savings of 1.23% for one step and 1.32% for full bounds. Ratios of median per-query times to v2 were about 2.78 and 409, respectively. Both miss both thresholds. Timing is descriptive. The [runner](../experiments/scripts/bounds.py) retains per-query medians rather than all three timings, contrary to the recording plan. Assertions enforce decision agreement during execution. The archive alone cannot independently check every individual decision.

For [protocol 06](../experiments/protocols/06_edits.md), all recorded checkpoint read counts match the last valid checkpoint and no non-stale method reports errors in [edits](../results/raw/edits.jsonl). The [lazy implementation](../experiments/scripts/edits.py) checks accumulated cost between queries. With a threshold n it can pay up to n−1 reads, another n for the crossing query, then n to rebuild, at most 3n−1. Seed 12004 with an edit at age 1 and 16 queries actually pays 532 reads against 256 for replay. This rules out a general twofold bound. The lazy method is a separate policy from bounded inference. It uses the v2 sign certificate. Repeated suffix reads are counted even when they touch the same physical row. The subset analysis concerns the original final six rows starting at a fresh uniform prior, before corrections. There are \(6\cdot2^5=192\) directed single-addition tests and \({6\choose2}2^4=240\) adjacent squares. A violation disproves submodularity of that instance's binary reward. These tests share observations and cannot be treated as independent samples.

The second block verifies archive structure and the stated descriptive calculations. It does not rerun timings.

```sh
python3 -B - <<'PY'
import json,statistics,itertools
def rows(name):
    return [json.loads(x) for x in open('results/raw/'+name+'.jsonl')]
d=rows('bounds')
assert len(d)==384 and {(r['seed'],r['cap']) for r in d}==set(itertools.product(range(11000,11128),(2,3,9)))
for m in ['one','exact']:
    xs=[r for r in d if r['cap']==9]
    print(m,1-sum(r['reads'][m] for r in xs)/sum(r['reads']['base'] for r in xs),statistics.median(r['ns'][m] for r in xs)/statistics.median(r['ns']['base'] for r in xs))
e=rows('edits')
assert len(e)==64 and {r['seed'] for r in e}==set(range(12000,12064))
methods='cp1 cp16 cp64 full stale suffix lazy'.split()
for r in e:
    assert len(r['cases'])==56 and {(c['age'],c['queries'],c['method']) for c in r['cases']}==set(itertools.product((1,16,128,256),(1,16),methods))
    for c in r['cases']:
        m=c['method']
        if m!='stale': assert c['errors']==0
        if m.startswith('cp'):
            k=int(m[2:])
            assert c['reads']==256-((256-c['age'])//k)*k
    assert (r['subsets']['edges'],r['subsets']['squares'])==(192,240)
print(max(c['reads'] for r in e for c in r['cases'] if c['method']=='lazy'))
PY
```

