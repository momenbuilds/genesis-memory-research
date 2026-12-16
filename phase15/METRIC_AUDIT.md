# Evidence-item metric audit

`phase15/metrics.py` separates literal string coverage, content-token
(semantic) coverage, annotated evidence recall and evidence precision.  It does
not compute reader correctness; official judge scores remain the primary
metric.

## Audit sample

Twenty list/count questions drawn from the exposed LoCoMo development set were
inspected against retrieved contexts (`results/metric_audit_contexts.json`).
Rows and labels: `metric_audit.csv`.

- 18/20 rows agreed with a human assessment at the item level.
- **Numeric false positive (row 5):** gold count `2`, but the context contains
  `2 weekends ago`, unrelated to the number of beach visits.  Literal and
  semantic scores both report 1.0.
- **Literal false negative (row 10):** gold items `a doll`, `a film camera`;
  the context contains `doll`, `film`, `camera` separately.  Literal score is
  0, semantic score is 1.

## Consequences

- Literal coverage is a lower bound, not an answer-completeness measure.
- Semantic coverage tolerates aliases/paraphrase but can be fooled by numbers
  and shared words.
- Counts and negated/current-vs-historical facts need a stricter evaluator;
  this is why the Phase-15 reader result, not the metric alone, decides
  promotion.
- The metric is suitable for comparing representations on aggregate list
  questions, not for certifying individual answers.
