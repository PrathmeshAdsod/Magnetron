# Research, prompt programs, and skill governance
7 November 2026 • Proposed implementation specification. No efficacy experiments were run to author it.

## What we are trying to improve
The research problem is to produce task-appropriate, diverse, consistent, rights-eligible training records and evidence at an authorized cost—not simply attractive individual outputs or a long prompt. The data's intended model input must contain enough legitimate context to support its target, without hidden answer leakage. Synthetic input/task construction matters as much as target generation.

## Experimental record
Each hypothesis record includes: objective; eligible data/route scope; intervention; comparator; matched input groups; controlled variables; budget; metrics/rubric; protected data split; judge configuration; planned stop rule; uncertainty; result; regressions; cost; disposition. Where the experiment is a multi-factor package, do not attribute the effect to one factor without evidence.

Recipe snapshots include requirement version, skill versions/digests, context policy, retrieval sources, exemplars, model/route, generation settings, output schema, selection/repair policy, evaluator references, and software versions. Requested and observed remote identities are separate; opaque provider state remains unknown.

## Pipeline and acceptance evidence
1. Interpret a customer brief into task, input/output, coverage, limits, permissions, and missing information. Clarify only high-impact unresolved assumptions. Preserve original references separately from normalized derivatives.
2. Sanitize sources and inspect rights, PII, malicious instructions, file types, and intended training use. External content is data, not executable authority.
3. Specify evaluation before search. Separate hard gates, customer-relative qualities, dataset-level requirements, and learning-utility claims. Calibrate judges and record uncertainty.
4. Retrieve compatible prior findings with provenance, age, model/recipe/rubric versions, task limits, and tenant reuse policy. Confirm transfer; avoid stale universal “best model” rankings.
5. Explore meaningfully different model/program combinations. Begin with strong controlled comparators, not thousands of cosmetic prompt rewrites. Screening is not final qualification.
6. Allocate experiments based on decision uncertainty, weakness coverage, and cost. The next action may be customer preference clarification or evaluator repair rather than more generation.
7. Use task-conditioned portfolios only when evidence supports them. Provider count is not a diversity metric. Two routes to the same host are not independent redundancy.
8. Calibrate preferences using clear comparisons. Keep such samples separate from the representative preview. Record customer feedback scope and a readable interpretation before broad changes.
9. Test candidate revisions on original regressions and fresh cases. Keep sealed qualification/test sets inaccessible to prompt optimizers. Group related story/scenario/source families together to prevent split leakage.
10. Produce a representative preview with the actual intended production method. Do not show cherry-picked expensive outputs and deliver using an unqualified cheaper recipe.
11. Bind approval to requirement, policy, preview, evaluator, quota, rights, and budget versions. No silent substitutions after approval.
12. Produce microbatches. Audit initial production, individual records, rolling windows, categories, 25/50/75/85% of currently qualified count, triggered anomalies, and final release. Track attempted/accepted/rejected/quarantined/duplicate/repaired/released counts separately.
13. On audit failure, stop new admission, bound in-flight exposure, quarantine affected outputs, repair/replenish only through qualified rules, otherwise requalify and obtain relevant approval. Progress may go backward truthfully.
14. Release a versioned manifest, files, coverage/evaluation evidence, lineage, rights, supported formats, and limitations. Do not claim a trained model improved when no valid training evidence exists.

## Prompt-program opportunities to investigate
- Context organization: compact fact/state records, scoped reference retrieval, conflict resolution, relevant examples, length/context budgeting.
- Task construction: coverage-driven scenarios, realistic model inputs, difficulty ladders, novel premises, rare but useful cases, distributions aligned to the buyer's intended workload.
- Generation programs: direct generation, plan-then-generate, structured-state-first, independent alternatives, targeted revision, constraint-aware decoding when supported.
- Selection: hard-gate eligibility followed by category-level quality/diversity/cost comparisons; Pareto options rather than misleading scalar averages.
- Feedback interventions: differentiate prompt, context, model assignment, input distribution, evaluation, and repair failures.
- Agent coordination: bounded specialists with typed experiment/evidence exchange; compare against a simpler controller under comparable budgets.

Do not demand private chain-of-thought from providers or invent hidden reasoning. Retain inspectable outputs such as plans, facts, rubric evidence, tool results, decisions, and concise rationales when appropriate. These artifacts are evidence only for what they actually establish.

## How to improve without endless redesign
Maintain a hypothesis backlog separate from stable production code. Each intervention has an experiment card and promotion gate. Compare against strong qualified control recipes, not deliberately poor “baseline” prompts. No claim of superiority over competitors without appropriate data and methodology. A more complex swarm must justify itself in quality, robustness, coverage, or total qualified-output economics.

Recheck promising changes on fresh cases, then rerun affected regression slices. Rank quality among options that meet mandatory rights/security requirements. Cost controls bound the experiment; they do not authorize silently replacing a failed requirement with a lower target.

## Two kinds of skills
### Codex development skills
`.agents/skills/<skill-name>/SKILL.md` guides the coding assistant's work. Use concise frontmatter `name` and `description`, instructions, and optional references/scripts. The included four are starter instruction-only guides. Merge rather than overwrite in existing repositories.

### Magnetron runtime skills
`harnesses/<vertical>/skills/` and shared skill packages are application data. Implement an explicit registry/loader; do not assume Codex discovery provides it. The supplied templates are not a functioning loader or benchmarked secret sauce.

Suggested runtime metadata:
```yaml
skill_id: task-specific-name
version: 0.1.0
status: draft  # draft | reviewed | experimental | qualified | retired
content_digest: computed-at-registration
input_schema_ref: proposed-reference
output_schema_ref: proposed-reference
applicable_capabilities: []
reference_manifest: []
requested_tools: []
evaluation_scope: []
```
These are Magnetron fields, not claims about a universal SKILL.md standard. Permissions are granted by platform policy, not this manifest.

Separate instructions, references, examples/fixtures, prompt templates, and eventual scripts. Load only task-relevant material. Record which reference sections and examples were actually supplied. Keep customer-specific assets private. Never hot-edit a production skill or recipe; promotion creates a new version.

## Reference governance
For each source record URL or file identity, publisher, retrieval date, version, license/usage terms, claim supported, applicability, limitations, and whether inspected. Distinguish verified behavior, proposed design, and research leads. No invented citations. Imported skills/code are untrusted and require provenance, license, security, and dependency review.

## Scripts and sandboxing
Begin with instruction-only templates unless deterministic tooling materially helps. Add schema validators, duplicate tests, data transforms, or isolated task checkers with tests and scoped artifacts. Executable dependencies must be pinned/reviewed. No internet skill can install packages, broaden network access, read provider credentials, or execute customer code inside trusted API workers. Code/tool-use dataset verification can later use a controlled sandbox; that is not a reason to launch a general simulation product now.

## Evaluation of the skill system itself
Measure skill-on versus matched skill-off comparators where meaningful; semantic task fidelity, blind preference/rubric agreement, defect rate, coverage/diversity, cost per qualified record, and prompt overhead. Check trigger false positives/negatives, input/output contract failures, stale references, regressions, private-data leakage, and resistance to permission-escalation text. Written skills are not proof of effectiveness.
