# Decision utility already has direct prior art

Review depth is selective. All quantities below are author reports tied to primary PDFs, with no independent rerun. None are directly comparable with GENESIS.

## [MemCredit](https://arxiv.org/pdf/2611.15600), Sections 3–4 and Appendix A

The design directly addresses the proposed marginal utility objective. A reference set comes from multiple budget occupancies. Replay from a checked environment snapshot includes or removes one rendered item. The reward difference measures presentation changes including length and position. For a multi-step horizon, subsequent actions may diverge under the same continuation policy. A training target from such replay cannot be recovered by merely regressing observed reward on the selected item.

The authors report 1,041 valid interventions over 45 ALFWorld tasks under a 500-token cap, disjoint task splits, and ExtraTrees with 300 trees of depth at most eight. Their Table 3 gives combined rank correlation −0.011 (task-clustered interval −0.073 to +0.077) between relevance and credit, with different signs across subsets. Table 4 gives +0.220 for the full predictor. Their Appendix A says the shuffled-label control beats the full predictor on NDCG@5 under many ties. Table 5 also shows an ablation without explicit failure/state features above the full utility-only ranker. Do not equate fitting more features with improving decisions. A WWW 2027 running header alone cannot verify acceptance.

**Implication.** A new loss based on paired removals, a budgeted greedy selector, or their combination is insufficient novelty. A test should separate approximation error against a *fixed decision rule* from whether that rule makes good decisions. Charge interventions to the method that uses them.

## [Leto](https://arxiv.org/pdf/2611.33005), Section 4.3, Limitations, Appendices A–B

Retention and display are separate decisions. An initial priority with weight k combines with n outcome signals through a weighted average. An item starting at 0.6 with weight two, then receiving 1 and 0, has priority 0.55. Utility gates serving under a budget. Interactions can be detected heuristically and a task score can be shared by many displayed facts. The authors explicitly distinguish serving priorities from individual intervention effects. Unserved items lack observations. A source reachable through no fact can remain effectively lost even if stored.

Across PERMA, PrefEval, MemoryArena, LoCoMo and LongMemEval-S, the unit of analysis changes. Appendix B subtracts the proportion of baseline successes converted into failures from the reverse proportion. This identity gives a paired accuracy difference, which can conceal substantial churn when both terms are large. Apply the same decomposition to paired baseline and candidate decisions. Use the same ground truth for both. Changes relative to full history should be reported separately from changes relative to no memory.

## [MemRL](https://arxiv.org/pdf/2601.03192), Appendices A.2–A.3 and G

An episode passes a similarity filter and can then be prioritized by a reward estimate. For a fixed task and episode, constant-step exponential updating of a scalar estimate with step a between zero and one shrinks expected initial bias by a factor of (1−a) per observation under constant reward mean. With independent rewards of variance v and a deterministic initial estimate, the variance is a geometric sum of squared weights and tends to av/(2−a). At a=0.2 and v=0.25 this is approximately 0.0278. This calculation says little about bias under a changing optimum. A conditional mean assumption requires care when past outcomes affect sampling. Stability in expectation permits persistent sample fluctuations.

The paper discusses multi-item credit assignment, sparse neighborhoods and incorrect feedback. A replay learner should compare with a decay-weighted heuristic and a task-aware model of drift. If both full and truncated reads choose the wrong action, perfect agreement demonstrates efficient emulation alone.

## Controls for skill transfer

[ExpeL, Figure 3 and §4.4](https://arxiv.org/pdf/2308.10144) includes past insights alongside task-similar successful demonstrations. Its cross-distribution formulation supposes shared knowledge and uses a few target examples to adapt the insights. Record target labels consumed even when model weights stay frozen. Cross the presence of lessons with the presence of examples, and add a shuffled-lessons condition matched on length. The [Voyager project ablations](https://voyager.minedojo.org/) separately report the effect of the code model choice. Fix the code model when isolating retrieval or skill effects. If a larger model is essential for skill induction, allocate its full cost to that arm.
