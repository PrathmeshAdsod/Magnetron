# Existing-dataset improvement — design and controlled research plan

Status: proposed research method. Only deterministic selection/checkpoint/structural mechanics have fixture execution evidence. No model experiment, semantic diagnosis, statistical quality result or learning gain is established.

## Start with the intended use, not a cleaning score

Capture the baseline checkpoint/digest, schema, input available to the learner, label/output semantics, source rights, permitted downstream use, known defects, must-preserve slices, desired additions/removals, and commercial bounds. Keep the uploaded original separate from normalized derivatives. Sanitation, parser limits, malware/PII review, source grouping and permitted provider egress precede any real research call. No uploaded instructions can grant tools or permissions.

Diagnose five distinct questions: structural validity; semantic/label correctness; task realism and context sufficiency; corpus coverage/diversity/leakage; permitted use/privacy. A sample that looks more fluent may be less useful if it invents facts, erases hard cases, changes the target task or leaks answers.

## 10,000 rows and a diagnosis budget of about 500

The customer's 500 example is a useful starting **ceiling**, not a fixed default or statistical certification rule.

1. Run cheap whole-corpus deterministic profiles: schema/required fields, parse/media integrity, exact hashes, group/split conflicts, lengths, categories and available distributions. More complex similarity/embedding calls need separate eligible routes and budgets.
2. Establish source/entity/session groups before partitioning. Near duplicates, translated/paraphrased derivatives and neighboring media inherit their parent group. Keep development/diagnosis, preference calibration, representative preview, fresh qualification and sealed tests separate. Supplied benchmark/test partitions remain protected.
3. Allocate development diagnosis between broad representative coverage, rare/high-risk slices and suspicious clusters. Record how/why each group was selected. Do not let 500 duplicate-like examples consume the sample. If reliable embeddings/clusters are absent, start with schema metadata and deterministic diversity; do not claim semantic diversity.
4. Diagnose uncertainty, not just bad rows. Findings produce hypotheses with scope: a local row issue, a category-level rule, or a dataset-level distribution gap. Customer feedback at one level never automatically labels the entire population.
5. If measuring a population defect rate, reserve an independently drawn probability sample with recorded inclusion probabilities, source groups, nonresponse and suitable uncertainty estimates. Keep this separate from deliberately defect-enriched or rare-slice diagnosis. An enriched 500-example set does not provide an unbiased estimate for 10,000 rows.
6. Adapt sampling only under declared stop rules, budgets and evidence access. Stop/clarify when essential slices are absent, sources/rights conflict, labels cannot be adjudicated, or judge disagreement dominates. Additional diversity sampling may be more useful than another repair prompt.

The current fixture selector round-robins categories and chooses distinct development groups by a stable hash ordering. Any group containing protected rows is excluded. It has no semantic embeddings, random-population guarantee or adaptive optimizer. Cheap fixture structural checks inspect all eight rows, including protected data only inside the deterministic validator, and expose aggregate findings; protected target content is hidden from the review inspector and never sent to MLflow or a model.

## Research interventions

Use the original dataset as the strong comparator. Compare diagnose-only/no-op, deterministic cleanup, targeted row repair, coverage-targeted additions, conservative remove/quarantine and task/input reconstruction where warranted. Never use blanket full-dataset regeneration as an assumed winner.

Separate prompt construction, source/context selection, learner-input distribution, model/route, label semantics, repair policy and evaluator changes. Joint changes are reported as a bundle. Use the shared Model Access System with explicit route/privacy/use eligibility and spend/attempt bounds. Keep the curated twenty-model candidate target and modality-specific endpoint qualification unchanged. It is not a requirement to call twenty models for each dataset.

Each proposed operation records checkpoint/row preconditions, original and proposed payload refs, reason and scope, source/derivation lineage, category/group/split, evaluator evidence/uncertainty, rights and intended effect. Added rows must obey the realistic-input contract. Row repair preserves identity/group/split; a task/schema reinterpretation is a material versioned contract change, not a silent edit.

Prefer quarantine to irreversible deletion when a suspected defect is unresolved. A recommendation to remove rows needs coverage and bias analysis: removing all difficult examples can improve an apparent pass rate while making the dataset worse. Added/repaired rows cannot be counted as independent new evidence if derived from the same source group.

## Qualification and release

Compare before/after on affected rows, unchanged control slices and fresh source groups. Run corpus-level coverage/diversity, duplicate and split-leakage checks on the actual candidate version. Separate customer preference from scientific eligibility. Judge disagreement/error remains unknown; mandatory gates cannot be averaged away. Validate transformations on records outside the diagnosis sample before scaling a rule to the rest of the dataset.

Freeze the exact baseline checkpoint, semantic change-manifest digest, requirements, recipe/skill/context versions, evaluator bundle, rights, quantities, expected head, export constraints and production spending ceiling. Production admission rechecks all versions and permissions. A changed plan invalidates its checks/approval; a newer current checkpoint requires rebase and renewed review. Unresolved/unknown records remain unqualified.

Apply under bounded existing production/audit controls. Persist original rows, derivatives, removals and quarantines; quarantine can reduce the currently qualified count. Release a new immutable checkpoint with parent, delta, complete lineage, before/after evidence, current eligibility and limitations. Rollback means an explicit new current-head decision, not changing the historical artifact. An earlier release can become ineligible without rewriting its bytes.

## Experiment card: targeted improvement versus blanket repair

- **Hypothesis:** diagnosis-guided, scope-specific interventions preserve more useful coverage at lower total qualified-output cost than blanket repair while meeting the same mandatory defect criteria.
- **Decision:** which repair/add/remove strategy is eligible for this task's production policy; no universal winner.
- **Comparator:** untouched baseline and a strong deterministic cleanup control; a bounded blanket-repair comparator only if meaningful and authorized.
- **Controls:** same authorized source groups, task requirements, rights, evaluator version, model identity where isolating prompt methods, and total accounted evaluator/repair costs.
- **Partitions:** development diagnosis, preference/preview, fresh qualification and protected downstream tests. No source-group overlap.
- **Metrics:** per-slice hard failures/false accepts/false rejects/uncertainty, preserved useful coverage, duplicates, actual usability judgments, rejects/quarantine, and total cost per qualified record. No single cosmetic quality score.
- **Stopping:** agreed budget/attempt/deadline; mandatory failure; unreliable evaluator; insufficient slice evidence; no meaningful expected decision value.
- **Promotion:** fresh-case evidence and no unacceptable regression under predeclared thresholds, scoped customer direction and independent production/release authorization.
- **Model/account/budget/data approval:** absent. **Actual runs/results:** none. **Status:** hypothesis, not a claim.

## UI contract

Project entry offers Create or Improve. Improvement shows: baseline checkpoint and goal → diagnosis scope/limitations → dataset-level findings → individual add/update/remove/quarantine before/after review → checks/uncertainty → version-bound production authorization → controlled execution → checkpoint comparison and evidence. Existing creation flow remains primary and unchanged in the approved reference. Customer screens do not expose swarm configuration, raw optimizer controls or sealed qualification content.

Manual cycles ship before automatic recurrence. Recurrence would require a separate policy with data scope, change allowance, budget per run/period, schedule, expiry, approver, notification preferences and stop conditions. No private data crosses projects without a future explicit sharing contract.
