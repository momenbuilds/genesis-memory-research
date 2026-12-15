# Questions for a skeptical seminar

**Did you invent a new inference algorithm?** We adapted backward inference and pointwise dominance to skipping record fetches. [Prior art](../NOVELTY_MATRIX.md) covers the central operators. Priority for the application remains open.

**Why not maintain a running state?** Do so on a live stream. The [timing comparison](../results/processed/cost.csv) favors it. Cold reads matter after invalidation or when building an unmaterialized view. The frequency of those workloads is unknown.

**Does 90% fewer rows mean 90% fewer tokens?** No. A row is one vector of likelihoods. A model prompt includes headings, examples and tokens. The [reader probe](../experiments/protocols/03_reader.md) tests that separately.

**Why trust an exact argument with floating point?** The certificate uses integers. We multiply by common positive scales and never require a rounded probability for the action. Floating implementations in later learning tests carry no such guarantee.

**Can it throw old records away?** Only for this decision. A later query or edit can need them. It does not provide a deletion protocol.

**Is the suffix minimal?** The basic one can overread. Full bounds are minimal only under the broader Cartesian uncertainty set. The [paired-rule example](../reviews/mathematics_review.md) defeats a stronger statement.

**Did you train an agent?** The numerical learner updates weights over a supplied library. No foundation model was trained. Held-out inputs test transfer within families. [Three-bit rules](../results/raw/transfer.jsonl) expose the limit.

**Does a repeated rule imply permanent learning?** No. A slow prior helps when the schedule recurs. [The all-new control](../results/raw/recurrence.jsonl) tests the cost of that assumption.

**Why not compare with Supermemory's public score?** [Their labels](../competitors/supermemory.md) assess answers with a specific pipeline. Our coverage and decision metrics have different units. No ranking is possible.

**Is this ready to submit?** No. See the [rejection](../reviews/adversarial_review.md), [response](../reviews/response.md) and [open work](../RESEARCH_GAPS.md).
