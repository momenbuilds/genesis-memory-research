# Novelty assessment

See the [register](literature/paper_database.csv), [mathematical review](reviews/mathematics_review.md) and [adversarial review](reviews/adversarial_review.md). No exhaustive priority claim.

|Proposition|Closest verified precedent|Classification|
|---|---|---|
|Select by outcomes or paired interventions|[MemCredit](https://arxiv.org/pdf/2611.15600), [Leto](https://arxiv.org/pdf/2611.33005), [Hindsight code](https://github.com/vectorize-io/hindsight/blob/11f9503cc3ab38c8b1d886d17bcf7a39ed2ae526/hindsight-api-slim/hindsight_api/engine/search/decision_reranker.py#L72-L95)|Established. A uses a full-feedback heuristic.|
|Compressed history, time and evidence chains|[Memory OS](https://arxiv.org/abs/2506.06326), [BELIEFMEM](https://aclanthology.org/2026.findings-emnlp.576/), [Zep](https://arxiv.org/abs/2501.13956)|Established directions. B is a histogram control.|
|Switching posterior over procedures|[Fixed Share, §IV.A](https://arxiv.org/pdf/1311.6536#page=6)|Established. C implements the reference.|
|Skills and adaptation to returning policies|[Agent Workflow Memory](https://arxiv.org/pdf/2409.07429), [Robinson and Herbster, Algorithm 2](https://proceedings.neurips.cc/paper_files/paper/2021/file/3e9f7c16bd1cdea78f8e2eea72dfdfbe-Paper.pdf#page=7)|Established. D selects a supplied procedure. Protocol 09 adapts the latter sharing update.|
|Budgeted selection|[AdaGReS](https://arxiv.org/pdf/2512.25052), [MemCredit](https://arxiv.org/pdf/2611.15600)|Established. E is a simple instance.|
|Stop when hidden facts cannot change a decision|[Same-decision probability](https://ijcai.org/proceedings/2013/372), [pointwise dominance](https://cdn.aaai.org/ojs/7747/7747-13-11276-1-2-20201228.pdf#page=6)|Established objective and test. F applies it before a log fetch. Engineering adaptation.|
|Shortest contiguous suffix under rectangular uncertainty|[De Bock, Example 9](https://arxiv.org/pdf/1701.08661#page=25), [imprecise HMM](https://arxiv.org/pdf/1210.1791)|Immediate specialization and corollary. Minimality fails for paired emissions.|
|Replay after edits or a common majority for many queries|[Dynamic inference](https://arxiv.org/abs/1408.1479), [weighted majority](https://homepages.math.uic.edu/~lreyzin/papers/littlestone94.pdf)|Engineering adaptations. Balanced message trees remain untested.|
|Varying distractor sessions under frozen rankings|[LongMemEval](https://github.com/xiaowu0162/LongMemEval) and [LoCoMo](https://github.com/snap-research/locomo) supply the corpora. [AdaGReS](https://arxiv.org/pdf/2512.25052) addresses redundancy differently.|Potentially original empirical diagnostic. The specific reversal is exploratory. No universal failure claim.|

Searches included counterfactual marginal utility, belief memory, drift, filter forgetting, backward stopping, exact suffix, robust inference, credal networks, decision stability, POMDP dominance, dynamic evidence, early ensemble exit, switching with memory and mixing past posteriors. The later searches changed attribution. Citation chaining and prior rank diversity studies need more work.
