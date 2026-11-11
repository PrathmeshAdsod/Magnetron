# Advanced harness research and design review

7 November 2026 · Research revision 1 · **Proposed design; no capability qualification or live experiments**

Founder direction: make the standard Magnetron product strong enough to earn customer trust on advanced tasks; support proprietary custom data/evaluation processes when needed; investigate complex examples, evaluation weaknesses and architectural implications before further product implementation.

This package is a research conclusion and a reviewable specification. It does not authorize paid calls, private-data transmission, deployment, vendor changes or production coding. Existing implementation remains the local foundation described in [current readiness](../../CONTEXT_READINESS.md). The approved landing and app source are preserved.

## Read together

1. [Primary-source evidence and limits](SOURCES.md): inspected literature and documentation, with inspection depth and what each source does and does not establish.
2. [Advanced casebook](CASEBOOK.md): 28 authored cases across seven families, four bespoke compositions and seven worked failure/recovery traces. These are proposed acceptance workloads, not solved examples or generated datasets.
3. [Workflow, contracts and context](WORKFLOW.md): shared architecture, modality-specific methods, task construction, RAG/web research, typed records, versioning, budgets and existing-dataset improvement.
4. [Evaluation and assurance](EVALUATION.md): correctness oracles, judge calibration, uncertainty, leakage, coverage, production checks and release evidence.
5. [Research experiments and decision register](EXPERIMENTS.md): controlled comparisons, stopping rules, unresolved questions, code-entry gates and sequenced implementation proposals.
6. [Standard product, custom engagements and trust](CUSTOM_AND_TRUST.md): what can be customized, IP/access boundaries, customer flow, capability claims and acceptance.
7. [Adversarial design review](RED_TEAM_REVIEW.md): concrete attempts to break the proposal, residual weaknesses and disposition.

## Conclusions recommended for review

**1. Build shared authority and specialized science.** Identity, budgets, rights, project boundaries, versions and release enforcement belong to the platform. Each family owns its task representation, construction methods, checks, evidence and repair options. Domains such as law and finance compose those capabilities through reviewed domain packs; a project pins its own requirements and recipe.

**2. Design the evaluator and task together before generating targets.** A difficult-looking task may be ambiguous, impossible, underspecified, leaked or ungradable. Every task family needs an answerability contract, an admissible-input boundary and a way to tell candidate error from evaluator error. Some valid records teach clarification or abstention.

**3. Make scenarios and input distribution first-class.** Begin from task/scenario constraints and legitimate learner inputs. Obtain necessary reference evidence, then generate/derive a target. Do not reverse-engineer every easy question from a convenient answer or include context the eventual learner will not receive. Difficulty and novelty must be demonstrated across independent groups.

**4. RAG needs eligibility, sufficiency and support checks.** Search discovers candidate sources. Retrieval selects evidence. Claim checking assesses how the output uses it. Dates, jurisdiction, authority, conflicts, rights, disclosure and revocation remain separate. Top-k limits spend/context size; it does not prove evidence completeness. The current lexical matcher is a control for research, not the final scientific method.

**5. Qualify evaluators before letting them optimize generation.** Use natural hard errors, controlled corruptions and domain adjudication. Measure false acceptance, false rejection, abstention and bias by slice. A bigger model or a panel of models is not automatically an independent oracle. Keep protected qualification data inaccessible to optimization.

**6. Maintain multiple outcomes.** Generated, structurally valid, semantically qualified, preference-accepted and released are distinct. Unknown, unsupported, contradictory, unavailable and out-of-scope must remain visible rather than being collapsed into pass or generic failure.

**7. Advanced support is a bounded contract.** Define modality combinations, source conditions, language/duration/resolution/schema/embodiment limits, available evaluators and qualified routes. Solve and qualify demanding cases within that envelope; escalate new requirements into scoped research. No claim to solve every hard business problem is justified.

**8. The standard product must earn its own trust.** It receives task-specific configuration, meaningful previews, audit evidence, original/versioned datasets, transparent limits and dependable handling of failure. Custom engagements add research or extensions; they do not purchase weaker safety or correctness gates. Proprietary client assets stay isolated.

## What remains unchanged

- Synthetic data and evaluation across all seven families remain the initial qualification target. Language-first integration is an implementation order, not a silent scope reduction.
- Customer applications and business operations remain customer-owned. Magnetron creates data/evaluation workflows and evidence.
- GCP Cloud Run scale-to-zero, Tasks/Jobs, Neon PostgreSQL, R2/static assets, Firebase identity and external inference APIs remain the selected HLD.
- Shared model access remains an in-worker subsystem. Twenty curated reasoning/vision candidates is a research-pool target, not twenty calls per task. Specialized modality routes require their own qualification.
- No self-hosted inference, GPU/weight service, training/compression/simulation product runtime, online Decision API, cross-project retrieval or autonomous recurring paid research is introduced.

## Evidence labels

| Label | Meaning here |
|---|---|
| Inspected source fact | A narrowly scoped mechanism/finding actually read in a primary source; not reproduced by Magnetron |
| Authored case | A fictional workload used to reason about design; no customer, metric, successful run or dataset is implied |
| Proposed design | Recommended contracts/workflow/controls, requiring implementation and review |
| Unrun experiment | A falsifiable comparison with declared controls; no result or winner |
| Locally tested foundation | Prior fixture/engineering evidence only; this research did not rerun product tests or establish scientific quality |
| Qualified capability | Requires the future capability-specific evidence and release conditions; none is newly granted by this document |

The literature provides useful failure mechanisms, competing evaluation ideas and reproducibility lessons. It does not establish the best Magnetron recipe, current provider suitability, customer demand, privacy guarantees, legal accuracy or commercial economics. See the residual risks and code-entry gates before implementing these proposals.

## Research-package verification

Documentation checks found all 32 case IDs, seven worked traces, 33 source records, twelve experiment cards and thirty risk scenarios, with no missing/duplicate cases or broken local links. SHA-256 comparisons found all 40 inspected application, test, migration, configuration and infrastructure files unchanged, and all thirteen locked landing assets match the design lock. The machine-readable record is [VALIDATION.json](VALIDATION.json). These checks establish document consistency and preservation of the inspected files; no product tests, scientific experiments or live integrations were run for this research phase.
