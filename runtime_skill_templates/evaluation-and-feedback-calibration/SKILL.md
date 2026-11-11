---
name: evaluation-and-feedback-calibration
description: "Calibrate task-specific evaluation and convert scoped customer feedback into testable interventions; not arbitrary universal quality scoring or release authorization."
---


# Evaluation and feedback calibration
Status: authored draft; unqualified.

## Inputs / outputs
Inputs: versioned rubric, representative contrasting examples, permitted customer/domain judgments, candidate records, feedback scope.
Outputs: evaluator calibration evidence, disagreements, passage-level reasons where applicable, intervention proposals, regression checks.

## Method
Separate structural hard gates, uncertain semantic checks, subjective preferences, and dataset/learning claims. Test meaningful negative examples, formatting/order perturbations, length bias and unsupported praise. Blind provider labels when appropriate. Check reviewer agreement and false accepts/rejects; distinguish uncertainty from failure/pass.

Interpret feedback at record/category/project scope. Propose prompt/context/model/input-distribution/repair/evaluator changes according to the diagnosed issue. Recheck original failures plus fresh cases and protected regressions. Summarize broad preference changes for customer confirmation when they alter project interpretation.

## Failure / boundaries
Missing evidence, disagreement, tool error or scope ambiguity is review/unknown, never pass. A judge cannot change a hard threshold or issue release approval. Calibration cases are not sealed final tests.

## Reference
Use `references/feedback-worksheet.md` and retain rubric versions with each assessment.
