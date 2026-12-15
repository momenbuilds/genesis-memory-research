# Finite state, indefinite history

## The full reader gets a strong implementation

[Universal Codes from Switching Strategies](https://arxiv.org/pdf/1311.6536), §§II, IV.A and Figure 5, gives the expert hidden Markov model view of Fixed Share. Mark an expert as the current state. With probability a, resample from a distribution w. Otherwise persist. If w is uniform over K states, the probability of a different expert is a(K−1)/K. With K=2 and a=0.1 this is 0.05. A rule forcing a switch at rate 0.1 is a different model. State conventions must match across implementations.

Given a normalized K-vector of posterior masses, blend with w and pointwise multiply by the new likelihoods, then renormalize. For this transition family one forward update costs linear time in K and only K stored probability values plus model and observation storage. Consequently, a reverse scan has no automatic speed advantage. Compare against cached filtering when evidence arrives once in order. Examine archive queries with an unknown prior, changing models, retroactive edits, or sparse reads where preprocessing has a price. Evaluate storage and query time jointly. The paper's log-loss regret guarantees concern coding. They cannot simply be restated as bounds on the fraction of classification errors.

## Forgetting versus finite decision agreement

[Douc et al.](https://arxiv.org/pdf/math/0703836), introduction, frame the comparison between filters with different initial laws. [Douc et al.](https://arxiv.org/pdf/0712.0285), §3 and Theorem 2, bound total variation through coupling constants. Read these as precedents for reducing sensitivity to a remote boundary. A reproduced prediction still depends on the assumed likelihoods, transitions and losses.

Illustration derived here. If two beliefs for a binary state are 0.49999 and 0.50001, a small total variation distance still allows opposite decisions under symmetric loss. Beliefs of 0.51 and 0.99 select the same action despite much larger distance. Thus test the decision itself when that is the output. For bounded payoffs the error in an expected payoff is bounded by the payoff range times total variation. Apply that inequality to the *difference* of two payoffs. This follows by subtracting the minimum difference and bounding the sum over positive probability changes by their total mass. A margin above this bound is sufficient for an invariant action. It can be conservative. Agreement under equal costs says little about changed asymmetric costs.

## [Bayesian Online Changepoint Detection](https://arxiv.org/pdf/0710.3742)

Full seven-page extracted text review, including captions. Equation typography and plots should be cross-checked against the PDF before typesetting. Sections 1–2 assume contiguous segments, independent segment parameters, and conditionally independent observations within each segment. The hidden quantity is the age of the run. Filter over all possible ages, evaluate the observation predictive probability at each age, and split mass between growing that run and resetting. Normalize after combining reset mass. A geometric gap distribution gives constant hazard. The paper distinguishes known fresh initialization from a prior proportional to the survival function when entering midstream.

In Algorithm 1 with constant hazard 0.1, masses 0.6 and 0.4 and likelihoods 0.5 and 0.25 give pre-split weights 0.3 and 0.1. Growth admits weights 0.27 and 0.09. The remaining 0.04 is reset mass. Divide by 0.4 for normalized probabilities 0.675, 0.225 and 0.1. Under this timing convention the probability of age zero stays at the hazard. Evidence about *recent* changes is in the full run-length distribution. Equations 4–5 use the incremented run length for hazard indexing. Reconcile the algorithm box with that definition before coding a nonconstant hazard.

For conjugate models, compact sufficient statistics are retained per possible age. Section 2.4 gives linear worst-case per-step time and space in history length. Dropping low-mass tails is an optional approximation. A claim of unchanged future decisions needs additional conditions. Sections 3–4 illustrate varying means, varying variances and event rates on well logs, market returns and disaster data. The figures support an illustration of modular inference. They do not compare memory systems or validate predicted task utility. No appendix in this version.

## Compression and uncertainty

[The information bottleneck method](https://arxiv.org/pdf/physics/0004057), §3.2, links compression to distinguishing distributions of a relevance variable. A decision-only representation can identify beliefs that differ in probabilities but agree on the best action. Treating one decision as sufficient for every future question would lose calibration, alternative actions and changed costs. Compare action accuracy and probabilistic scoring separately. A count of evidence rows inspected measures neither mutual information nor tokenizer cost.
