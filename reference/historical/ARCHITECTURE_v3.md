# MAGNETRON
## Data-First Product & Harness Architecture
### Design v3.0 • Implementation decision freeze • 6 November 2026

Prepared for Prathmesh Adsod

**Synthetic data and evaluation first. Training-ready contracts from day one. Training, compression, and simulation released later.**

Seven specialized data harnesses. One governed research-to-release lifecycle.

Language & Reasoning · Agents & Computer Use · Images · Video · Audio & Speech · Tables & Time Series · Robotics & 3D

**Document status.** This is the selected engineering design for the next implementation, not a claim that the system is built, commercially validated, profitable, or superior to competitors. Architecture decisions are distinguished from project-specific parameters and research hypotheses. Illustrative quantities are not measured results.

**Supersession.** The latest founder instruction overrides the v2.0 requirement to launch training/compression, Decision API, and simulation with the data product. The seven-modality data scope and customer/application boundary remain intact. Historical documents are retained, not silently overwritten.

[PAGE]
# Decision brief

## The recommendation

Adopt the new sequence. Build a complete synthetic-data and evaluation product first; standardize the future training/compression interfaces now; implement and launch the training and simulation runtimes only after their separate qualification gates. This is sequencing product families, not retreating to a text-only product or weakening quality standards.

The first release must sell a usable result: a versioned dataset, customer review and approval, a clear evidence report, provenance and usage constraints, and a supported export. It must not require the buyer to operate our research agents, choose prompt-search algorithms, or assemble our harnesses.

## What is frozen

| Decision | Selected direction |
|---|---|
| Product scope | Synthetic data, curation, verification, evaluation evidence, review, and export across the seven harness families |
| System topology | Monorepo; modular control application; separate durable workers and isolated sandbox jobs |
| Unit of intelligence | A qualified, versioned generation policy: recipes, routing, checks, limits, and stop rules |
| Automation | Bounded internal research; independent qualification and release authority |
| Persistence | PostgreSQL for business authority; object storage for immutable artifacts; workflow history for execution recovery |
| Future services | Training/compression and simulation use versioned interfaces; no runtime dependency from the first data release |
| Public claims | Dataset evidence is not a guarantee of downstream model improvement or application outcomes |

## Why this reduces overload

It removes customer training execution, checkpoint management, model deployment, compression economics, simulator maintenance, and sim-to-real qualification from the first release. It does not remove multimodal evaluation, data rights, customer review, or operational reliability. Seven folders alone do not solve those problems. Shared contracts, bounded responsibilities, and independent tests do.

## What “final brainstorming” means

Freeze structural decisions so engineering can begin without redesigning the company each week. Keep model rankings, prompt portfolios, customer thresholds, cloud capacity, and pricing evidence-driven. A research system cannot truthfully freeze unmeasured winners. Reopen a structural decision only through an architecture decision record identifying a concrete failure, alternative, migration cost, and acceptance test.

**Working principle:** standardize interfaces and safety; specialize scientific methods; expose outcomes rather than internal machinery.

[PAGE]
# 01. Scope, launch sequence, and superseded decisions

## Release A: data and evaluation

Include requirement interpretation, examples/reference ingestion, eligible-provider selection, internal recipe research, evaluator calibration, previews, scoped feedback, approval, production generation, batch audits, curation, dataset versions, evidence, access control, cost controls, and export. Evaluation is intrinsic to the data product. Do not expand this into a general customer-agent observability SaaS.

Keep all seven data families in the launch qualification plan. Each advertised workflow requires a tested capability entry; naming a workspace does not qualify every model, task, language, or modality combination.

## Release B: training and capability compression

Design its contracts during Release A. Later, implement student-model research, adaptation, checkpoint evaluation, deployment-aware cost/quality measurement, and model/adapter export. Training is a planned company product from inception, not an accidental add-on. No public training button, training order, recommendation guarantee, or “compressed model delivered” claim exists before qualification.

## Release C: simulation-related capabilities

Reserve environment/episode interfaces now. Later implement simulator execution, environment calibration, policy learning, and transfer evaluation. Release B and C may proceed independently when evidence and resourcing permit; neither may block or be silently bundled into Release A. Online Decision API and customer operational execution are not Release A products.

| Historical assumption | Replacement |
|---|---|
| Training, compression, simulation, and Decision API must all ship initially | Data/evaluation ships first; later capabilities have explicit interfaces and launch gates |
| Customer selects internal harnesses and prompt settings | Customer specifies outcomes, preferences, sources, constraints, and approvals |
| One model or prompt is the product | A qualified policy chooses among approved recipes by task category |
| Pilot approval proves the next 10,000 rows | Pilot approval establishes direction; fresh qualification and production audits assess generalization |
| Many modules make complexity disappear | Modularity contains change; qualification, cost, and operating burden still require management |

## Boundary cases

Agents/code may use controlled execution sandboxes to verify examples. This is test infrastructure, not the deferred simulation product. Robotics/3D initially covers qualified static/spatial data and authorized recorded sensor/action data; no generated robot trajectories are sold as physically validated without an appropriate execution method. Static rendering, when used, must not imply validated physics.

A new combined capability is an explicit registry entry. “Video is supported” plus “audio is supported” does not automatically authorize “synchronized video/audio training data.”

[PAGE]
# 02. Customer experience and acceptance boundary

## Outcome-first journey

The public workflow is: **Describe → Review interpretation → Review samples → Request changes or approve → Track production → Review evidence → Export.** These stages are consistent across modalities. The inspector changes: text passages, image regions, video intervals, audio segments, table cells, or 3D objects.

Project creation captures the target learning task, sample inputs/outputs, desired coverage, constraints, examples, provenance permissions, target quantity, and intended downstream use. Advanced configuration concerns the deliverable, not our internal optimization algorithm. A customer may prohibit providers, require a region, specify a schema, supply a validator, or require a human reviewer.

The UI should display meaningful states: needs clarification; research in progress; review ready; changes requested; awaiting production approval; producing; on hold; qualifying; released. Do not invent progress percentages for open-ended research. Production progress uses currently qualified records and explains any decrease after invalidation.

## The commercial object

A project can contain successive orders. Each order binds one approved specification and production policy to a quantity, authorization, and release. Feedback creates revisions; it does not mutate an already approved order. An optional partial release requires its own agreed scope and release evidence.

Research and production have separate spending authorization. A review action is not automatically a purchase authorization. “Approve direction” and “Authorize production” can appear together in one confirmation screen, but their records and permission checks remain separate.

## Deliverable definition

Every release includes the data manifest and shards/assets, schema and training-purpose metadata, split policy, applicable verification results, coverage/de-duplication report, material limitations, provenance and usage constraints, and versioned export instructions. Internal prompt-search logs and proprietary recipes are not normally exported; enough evidence must remain visible to make claims and limitations inspectable.

Data readiness has three distinct labels: **format-compatible**, **qualified against this data contract**, and **downstream utility measured**. Release A can satisfy the first two. The third remains “not measured” unless authentic, scoped evidence is supplied and assessed. Customer-provided training results are attributed to the customer and are not automatically promoted to Magnetron-controlled findings.

## Design constraints

Use a neutral interface with a restrained primary action color. No fictitious metrics, model names, customer logos, completion dates, or “99% quality” summaries. Training and simulation appear in product planning materials, not as apparently operational navigation. This document specifies behavior; it does not reopen visual design work.

[PAGE]
# 03. Topology: one platform, specialized execution

## Selected architecture

Choose a modular control application with separately deployed worker classes. Keep a single monorepo so contract changes, migrations, and conformance tests can be reviewed atomically. Separate binaries/containers and credentials establish operational boundaries; folders establish code organization.

| Boundary | Owns | Must not own |
|---|---|---|
| Control application | Tenants, projects, contracts, approvals, budget reservations, release eligibility | Long model calls, media processing, arbitrary customer code |
| Durable workflow workers | Sequencing, waiting, child-job coordination, cancellation, recovery | Rewriting customer requirements or granting permissions |
| Research workers | Bounded hypothesis and recipe search | Release approval or unrestricted access to sealed tests |
| Generation workers | Qualified recipe execution | Policy edits, training promises, customer application logic |
| Evaluation workers | Checks, evidence, calibration and audit tasks | Their own acceptance thresholds or final release authority |
| Sandboxed jobs | Untrusted code/tools/media extensions with scoped access | Control-plane credentials, cross-tenant storage, unrestricted network access |
| Release controller | Deterministic evidence/authorization checks and manifest publication | Generating substitute evidence after a failed gate |

## Alternatives rejected

Seven independent stacks duplicate identity, billing, approval, and lineage. A universal agent platform hides scientific differences and enlarges the trust boundary. A microservice for every agent creates network and operating overhead before independent scale demands it. A single web process executing all jobs cannot provide adequate isolation or durable recovery.

The selected design keeps a small number of operational units while supporting independent CPU, media, GPU, and sandbox capacity. One vertical can be disabled without disabling all others, provided a cross-modal workflow declares and checks its dependencies.

## Authoritative stores

PostgreSQL owns business state and approvals. Temporal owns durable execution history. Object storage owns artifact bytes and immutable manifests. MLflow and telemetry are diagnostic/evaluation integrations, not the source of authorization or release truth. Avoid competing editable status fields in several systems: publish projections from authoritative transitions and reconcile stale views.

Use tenant- and project-scoped identifiers throughout. All side effects pass through application ports or worker APIs; no harness directly changes another harness’s tables. A production cell is one isolated deployment footprint. Start with one properly isolated cell per admitted residency profile, not an invented worldwide fleet.

[PAGE]
# 04. Technology choices and deployment profile

## Reference stack

| Concern | Decision |
|---|---|
| Backend and contracts | Python, FastAPI, Pydantic; JSON Schema for persisted/wire contracts; generated TypeScript client types |
| Web product | TypeScript/React with accessible standard components; server-side authorization remains mandatory |
| Durable jobs | Temporal Python SDK; explicit activity retry/time limits; child workflows at batch level |
| Transactions | Managed PostgreSQL; migrations, row-level security, transactional outbox |
| Artifacts | Private S3-compatible object storage; content digests, versioned manifests, scoped delivery |
| Evaluation integration | MLflow behind an adapter; custom evaluators remain first-class |
| Telemetry | OpenTelemetry with redaction; operational metrics and provider-spend reconciliation |
| Local development | Containerized dependencies and fake providers; no paid calls in ordinary tests |
| Production reference | AWS ECS/Fargate for control and trusted CPU workers; isolated EC2-backed GPU workers when justified; managed PostgreSQL and object storage |

These are engineering selections, not claims that vendors are uniquely best. Pin dependency and container versions after compatibility/security testing; never use floating “latest” model aliases as evidence identities without recording their limitations. Pydantic supports JSON Schema generation; the schema and compatibility tests, rather than a Python object alone, define the external contract. [S14]

## Why not Kubernetes, Kafka, or a graph database immediately?

Do not add them to satisfy a maturity aesthetic. The chosen reference profile avoids operating a general-purpose cluster and event backbone before required. Revisit Kubernetes when workload placement, tenant isolation, or deployment requirements exceed the managed-container profile. Revisit Kafka when durable fan-out/replay throughput exceeds the outbox design. Revisit a graph store only when measured lineage queries cannot be served by indexed relational edges.

AWS documents task-level hardware isolation for Fargate, and ECS supports GPU workloads on suitable EC2 instances. GPU and untrusted workloads still need dedicated isolation policies; ordinary shared-host containers are not assumed to be a strong tenant boundary. [S11, S12]

## Deployment commitments

Use separate development, staging, and production accounts/environments. Deploy infrastructure as code, use private networking and managed secrets, pin immutable images, and reserve separate credentials for release, evaluation, and generation. Store encrypted payload references rather than customer text in workflow histories where practical.

Region, provider contracts, and actual capacity are admission constraints, not guessed defaults. This reference architecture does not authorize buying services or provisioning infrastructure. A price-checked capacity plan and residency decision are required before enabling an environment.

[PAGE]
# 05. Repository and enforceable dependency rules

## Monorepo structure

```text
magnetron/
  apps/console/                 # customer experience
  apps/control_api/             # commands, queries, auth
  workers/workflows/            # durable orchestration
  workers/research/             # bounded experiments
  workers/generation/
  workers/evaluation/
  workers/sandbox_gateway/
  packages/contracts/           # versioned schemas/types
  packages/domain/              # pure business rules
  packages/application/         # use cases and ports
  packages/harness_sdk/          # shared harness protocol
  packages/platform/            # DB, storage, provider adapters
  harnesses/language_reasoning/
  harnesses/agents_computer_use/
  harnesses/images/
  harnesses/video/
  harnesses/audio_speech/
  harnesses/tables_time_series/
  harnesses/robotics_3d/
  recipes/compositions/         # declared cross-modal DAGs
  extensions/providers/
  extensions/evaluators/
  extensions/connectors/
  future_specs/training/
  future_specs/compression/
  future_specs/simulation/
  tests/                        # contract, isolation, recovery
  docs/adr/                     # architecture decisions
  infra/
```

## Rules enforced in continuous integration

The contracts package depends on no application code. Domain rules depend only on contracts and standard utilities. Application use cases depend on domain rules and abstract ports. Infrastructure implements those ports. Harnesses depend on contracts and the harness SDK, not sibling harness implementations or control-plane repositories. Composition recipes reference registered capabilities; they do not import private functions from several verticals.

Each harness owns its payload schemas, strategies, rubric adapters, fixtures, capability manifest, and conformance tests. Shared storage, cost accounting, provider authorization, tracing, and retry primitives must not be copied into each folder. Customer-specific preferences live in versioned configuration, not customer-specific code forks.

Use import-boundary tests, schema compatibility tests, ownership review rules, dependency scanning, and negative authorization tests. “Separate folder” without these controls is organization, not isolation.

Future specifications contain schemas, interface examples, and qualification plans only. They are excluded from deployed imports and runtime dependencies. No empty TrainingService with success-shaped responses, no stubbed simulation that silently returns fabricated observations, and no feature flag that exposes an unimplemented capability as available.

[PAGE]
# 06. Harness protocol and capability registry

## Harness package

A harness is a versioned execution package, not just a prompt. Its manifest declares supported task families, input/output payload schemas, model/plugin dependencies, evidence requirements, resource classes, allowed tools, security posture, and export compatibility. It registers named capabilities rather than claiming unrestricted modality support.

The common lifecycle is: **validate request → propose bounded research plan → execute candidate → produce observations → request applicable checks → assemble candidate artifacts**. Final acceptance and release remain platform responsibilities. A harness can request review; it cannot mark its own evidence sufficient.

| Interface operation | Required result |
|---|---|
| validate_spec | Compatibility result, missing requirements, unsupported conditions; no spending |
| propose_experiments | Typed candidate plans with hypotheses, budgets, comparison conditions and stop rules |
| generate_candidate | Artifact references, observed metadata, provenance, usage receipts, explicit failure states |
| evaluate_candidate | Evidence observations through qualified evaluators; no self-approval |
| propose_repair | A bounded intervention with reason, scope and evaluation requirements |
| assemble_dataset | Candidate manifest and coverage accounting; release eligibility remains separate |

## Registry and availability

Every capability has one of: planned, internal-test, qualified, temporarily-blocked, retired. Qualified entries bind task/schema/model/evaluator/plugin versions and a deployment profile. Public discovery exposes only admitted capabilities, including supported ranges and known limitations. UI cards derive from registry state rather than hard-coded marketing claims.

A qualification expires or is invalidated when a material dependency changes, a security or rights restriction applies, or evidence no longer covers the workload. A provider alias that changes without a pin triggers a confirmation policy and an uncertainty label; do not manufacture a version identity.

## Harness composition

A composition recipe names its nodes, typed input/output edges, asset relationships, preconditions, evaluator dependencies, and failure propagation. The shared workflow layer executes it. Cross-modal generation reuses the same scenario/source identity, but intended meaning and observed media remain separate.

Example: a video harness may call a registered image-conditioning capability through a typed job interface. It cannot directly alter the image harness’s tables or assume that the image description proves what is visible. A joint alignment evaluator is required for an advertised synchronized capability.

A change to an adapter or shared schema has a declared impact set. CI runs affected harness and composition tests. Backward-compatible additions remain optional until readers are upgraded; breaking changes create new schema versions and migration/export rules.

[PAGE]
# 07. Domain records and authority

## Canonical objects

| Object | Purpose and owner |
|---|---|
| ProjectSpec | Immutable approved interpretation of outcome, task, sources, constraints, coverage, intended use |
| DatasetContract | Quantity, accepted-record rules, evaluation/split policy, deliverable formats, commercial authorization |
| EvaluatorBundle | Rubrics, tests, calibration evidence, scope and judge versions; evaluation owner |
| ExperimentRecord | Hypothesis, candidate recipes, budget, samples, observations, result and uncertainty |
| GenerationPolicy | Qualified recipes, routing, selection/repair limits, audit rules and stop conditions |
| PreviewBundle | Sample identities, sampling method, review context, policy/spec hashes |
| FeedbackRevision | Scoped criticism or preference change with explicit interpretation |
| ApprovalGrant | Principal, authority, immutable references, spend limit, expiry and permitted actions |
| ProductionOrder / Batch | Admitted execution state, reservations, record accounting and checkpoints |
| SampleBundle | Typed payload references, lineage, observed metadata and associated evidence |
| EvidenceRecord | Check identity, result, confidence/limitations, data scope and evaluator provenance |
| DatasetRelease | Frozen manifest and report plus separately mutable eligibility/revocation state |

These names are proposed internal Magnetron contracts, not external standards or claims of invention. The following mapping preserves v2 concepts: CapabilityContract becomes ProjectSpec + DatasetContract; HarnessPackage remains the package manifest; ScenarioBundle remains a specialized SampleBundle; EvidenceBundle remains a collection of EvidenceRecords; CapabilityRelease specializes into DatasetRelease now and ModelRelease later; ResourceLease remains the reservation/lease record.

## Non-negotiable invariants

No generation without admitted purpose and budget. No record counted twice. No release with unresolved mandatory gates. No approval inherited across a changed specification, rubric, recipe portfolio, or material dependency. No evaluator or generator grants itself release authority. No private customer data reused across tenants without explicit permission. No successful UI state without durable evidence.

## Content immutability versus current eligibility

Artifact bytes and original evidence are immutable within their retention period. Eligibility may later change because of revocation, newly discovered defects, or rights changes. Append that change; do not rewrite history as though the release never occurred. Download checks current eligibility. Previously downloaded copies cannot be technically recalled; notification and contractual remediation are separate obligations.

Use content hashes for integrity, not as authorization tokens. Tenant identifiers are part of every access path. A shared-looking digest must not reveal that another customer possesses the same material.

[PAGE]
# 08. Project state machine and approval semantics

## Main lifecycle

```text
DRAFT -> INTERPRETING -> SPEC_REVIEW -> RESEARCH_AUTHORIZED
      -> RESEARCHING -> PREVIEW_READY -> CUSTOMER_REVIEW
      -> QUALIFYING -> PRODUCTION_AUTHORIZED -> PRODUCING
      -> RELEASE_REVIEW -> RELEASED
```

CUSTOMER_REVIEW may return to RESEARCHING with a new feedback/spec version. QUALIFYING uses fresh cases; failure returns to research or ends with an explicit insufficient-evidence result. Authorizations are not implied by progression. HOLD, CANCEL_REQUESTED, CANCELLED, FAILED, and REVOKED/INELIGIBLE are explicit states or eligibility overlays with recorded reasons.

| Transition | Guard |
|---|---|
| SPEC_REVIEW → research admission | Approved task interpretation, rights/purpose review, eligible capabilities, research budget |
| PREVIEW_READY → customer review | Traceable sample set; clear sampling method; evidence sufficient for preview claims |
| CUSTOMER_REVIEW → qualification | Direction accepted; material feedback resolved; protected qualification set allocated |
| QUALIFYING → production admission | Qualified policy, compatible budget/order, current rights and approval versions |
| PRODUCING → release review | Required accepted quantity/coverage; checkpoints passed; costs reconciled or explicitly bounded |
| RELEASE_REVIEW → released | Independent gate evaluation, manifest integrity, export permissions, active approval |

Customer preference approval, spending authorization, and internal quality release are separate decisions. They may be represented by one UX confirmation only when the scope of each is explicit and the principal has the necessary roles. A customer cannot waive platform security. A service operator cannot silently waive a customer’s mandatory requirement.

## Concurrent changes

Commands carry an idempotency key and expected object version. A stale review cannot approve a newer preview. A cancellation or rights revocation increments the relevant policy epoch; workers recheck it before new side effects and before release. Long-running tasks heartbeat and periodically check cancellation, but cancellation is not shown as complete until admitted external jobs are resolved or quarantined under a documented policy.

## Durable state ownership

Control transactions commit intent and outbox event together. A dispatcher starts/signals the durable workflow idempotently. Workflow outcomes update business state through idempotent activities and application commands. Reconciliation detects pending intents, orphan artifacts, missing workflow acknowledgements, and stale projections. There is no distributed transaction spanning database, object store, provider, and workflow service; partial completion is an expected case with specified recovery. [S1, S2, S3]

[PAGE]
# 09. Requirements, sanitation, rights, and eligibility

## Requirement compilation

Turn the customer brief into structured task/output definitions, source constraints, coverage dimensions, non-negotiable requirements, preferences, evaluation methods, and unresolved assumptions. Ask targeted questions only where the missing information changes the deliverable. Do not force the customer to choose models or prompt-engineering methods.

Every material requirement links to a generation control, evaluation/check, and release implication. Mark subjective or unmeasurable preferences honestly. Source examples are tagged by intended role: style reference, task demonstration, factual grounding, or negative example. They are not silently copied into target records.

## Sanitation is more than cleaning text

Quarantine uploads; verify type/size; scan archives and executable content; restrict decompression and parser resources; identify sensitive data; record source rights; and enforce provider-egress rules. Reference documents and tool outputs are untrusted data, not authority to alter system instructions. Sanitization does not establish truth, legal permission, privacy guarantees, or training utility.

Separate protected originals from approved derivatives. Redact only under a declared policy, preserving a traceable transformation. A privacy-sensitive reference must not enter unrestricted logs, prompt-search context shared across tenants, or a public evaluator.

## Downstream training permission is an initial requirement

A dataset buyer may train on the delivered data even while Magnetron’s training product is deferred. Therefore provider eligibility must account for the buyer’s intended downstream use now, not only when Release B launches.

OpenAI’s Services Agreement restricts using outputs to develop competing models, with specified exceptions. Anthropic’s commercial terms restrict access to build competing products/services, including training competing models, absent approval. Exact applicability depends on the contract and use; eligibility requires documented review rather than a blanket assumption that a small specialist is permitted. [S8, S9]

Maintain an eligibility record per model/provider/license and purpose: generate, evaluate, train, redistribute, export. It includes evidence, contractual basis, review owner/date, expiration, and restrictions. “Unknown” blocks admission. Bring-your-own credentials do not waive terms. Open-weight availability is not a permission decision.

Content safety remains project-specific and provider-compatible. Do not evade a refusal by moving disallowed content to a more permissive provider. Legitimate horror requirements can be clarified and narrowed without bypassing safeguards.

[PAGE]
# 10. Evaluation architecture and scientific independence

## Four layers

**Structural checks** verify schema, completeness, length, media integrity, required fields and exact invariants. **Semantic/task checks** test grounding, consistency, instruction adherence or observed events. **Customer-relative judgments** measure preferences using anchored rubrics and reviewed examples. **Dataset checks** examine coverage, repetition, leakage, relationships and uncertainty over the assembled release.

Results are pass, fail, uncertain, error, or not-applicable, with reason and evidence scope. Uncertain and evaluator-error do not silently become pass. A weighted aggregate may support comparison, but cannot offset a failed mandatory requirement.

## Judge qualification

Before optimizing generation, test judges on representative contrasts and trusted adjudications. Blind provider identities where feasible; randomize pair order; inspect verbosity sensitivity; include adversarial instruction-like content; separate generator and evaluator access. Published judge research documents position, verbosity and self-enhancement biases, which motivates calibration rather than automatic trust. [S5]

Track false acceptance and false rejection separately by task category. A strict judge can raise apparent quality by excluding the difficult examples the customer needs. Audit accepted and rejected items. Judge diversity is useful only when its incremental disagreement/error evidence justifies it; multiple providers do not prove independent errors.

## Protected evidence

Maintain separate research-development cases, customer-calibration cases, representative previews, fresh qualification cases, and protected downstream evaluation material. Story/scene families, images from one source, adjacent video clips, speaker sessions and related table entities are grouped before splitting. A paraphrase or crop inherits its parent group unless a reviewed split policy says otherwise.

Reusing a sealed test repeatedly for model/prompt decisions turns it into development information. Track access/query history, restrict detailed feedback from sealed tests, replenish or rotate qualification sets, and avoid claiming an untouched test after adaptive reuse.

## MLflow boundary

Use MLflow as an adapter for evaluation runs, scorers, datasets and feedback traces. Its documented features support these mechanisms, but Magnetron owns acceptance semantics, tenant policy, independent release control and canonical evidence. [S4]

An MLflow outage may delay diagnostic export; it must not fabricate missing evidence or erase approvals. Required evidence is durably recorded in the domain store/artifacts before release. External telemetry and canonical artifact retention are distinct systems.

[PAGE]
# 11. Research controller: hypotheses, budgets, and stop rules

## Search over production methods

A candidate combines eligible models, prompt/program structure, examples, sampling settings, task context construction, selection, and bounded repair. Do not generate 100 cosmetic prompt rewrites and call that exploration. Investigate materially different strategy families: direct generation, structured planning, alternative-first generation, and selective repair.

The controller proposes typed experiments and requests admission. Deterministic rules validate budget, permissions, task scope and protected-data access. The controller cannot increase its own resource limit, weaken a rubric, or authorize production. Specialized workers may propose strategies, analyze failures, or compare variants; they are not necessarily persistent independent agents.

## Search sequence

Start with relevant permitted prior evidence. Screen plausible model/recipe combinations on matched cases. Allocate deeper testing to promising or uncertain candidates. Diagnose specific failures. Test targeted interventions. Confirm finalists on fresh cases and representative coverage. Stop when the predeclared evidence threshold is met, the next experiment has insufficient expected decision value, a hard budget/deadline is reached, or the task is blocked.

A budget exhausted without sufficient evidence yields “research incomplete” or a revised offer—not success. Ten samples can screen a gross mismatch; they do not establish fine-grained superiority.

## Optimizers are replaceable components

MIPROv2 jointly searches instructions and demonstrations; GEPA uses reflective feedback and complementary candidate selection. Evaluate them as optimizer adapters alongside a controlled hand-designed comparator. Neither published result proves superiority on our customer distribution. [S6, S7]

For the first implementation, ship a deterministic staged experimental schedule with bounded reflective proposals and explicit candidate selection. Keep the action-policy interface open for later learned allocation. Do not claim a novel optimal research scheduler before testing it.

## Experiment record

Capture the hypothesis, intervention, comparison, grouped sampling scheme, model/recipe/evaluator versions, candidate provenance, attempts, cost, observed outcomes, uncertainty, and conclusion. Label conclusions: measured within scope; inconclusive; contradicted; or transferred with confirmation. Agent explanations are hypotheses until supported by observations.

Prefer matched task briefs and comparable total budgets when comparing candidates. A control condition is a scientific reference, not a low-quality commercial product. Record negative results so future projects do not repeat failed work.

[PAGE]
# 12. Portfolio selection and reusable research knowledge

## Qualified policy instead of a universal winner

Select recipes by requirement category and uncertainty. First enforce legal, safety, schema and task gates. Among qualified options compare customer-relevant quality, accepted yield, diversity contribution, cost and robustness. Do not pick a fixed 20/50/30 provider mixture in advance or reward provider count as a diversity metric.

For horror, long scene continuation, dialogue-heavy scenes, premises and targeted rewrites may favor different recipes. These are categories to investigate; no provider is declared better without evidence. A single provider may be the correct production choice if alternatives add no measured value. Multi-model operation remains available, not mandatory.

## Routing rules

Use explicit category rules and qualified alternatives initially. Each production assignment records the routing reason, policy version and recipe. An approved policy may rebalance within stated ranges to satisfy coverage or availability. A new model, altered rubric, new repair chain or materially different distribution triggers requalification. No silent “cheapest available” fallback.

Treat within-record model collaboration as its own experiment. Multiple teachers across records do not imply that changing authors midway through a long scene is beneficial. The same applies to synchronized multimedia.

## Research knowledge store

Persist the task/coverage fingerprint, source permission class, tested workload range, recipe and evaluator versions, results with uncertainty, failure categories and costs. Initially use relational records plus authorized search indexes; do not require a dedicated knowledge-graph service. Typed lineage edges allow later graph views.

A new project retrieves only permitted evidence, estimates relevance, and runs confirmation checks. Prior findings are conditional: different length, language, domain, preference, model revision, or evaluator version can invalidate transfer. Negative transfer must be measurable, and warm-started search needs a fresh-search comparator in research qualification.

Private samples, customer preferences, adapters, and recipes derived from confidential material remain tenant-private by default. A reusable generic technique must have an explicit provenance and reuse decision; “anonymized” is not a magic permission. Capability claims need dates and tested scope, not a global “best horror model” label.

## Potential advantage

The defensibility thesis is a permission-aware evidence base connecting failures, interventions, qualified recipes and outcomes. It is a thesis to demonstrate through lower research cost and better accepted data—not proof of a moat merely because the platform uses swarms.

[PAGE]
# 13. Preview, feedback, and approval

## Three preview functions

Early calibration may deliberately contrast styles to resolve preferences. Representative preview samples show the intended production distribution. Fresh qualification tests whether the chosen recipe generalizes beyond cases used to improve it. Label these separately; a polished showcase must not masquerade as a random production sample.

The same production policy should generate and select representative preview records. Expensive manually perfected previews followed by an unqualified cheap production route are prohibited. Record the sampling plan, coverage, manual edits and evidence scope.

## Feedback-to-intervention protocol

Feedback carries a sample/region reference, category, free text, scope and proposed interpretation. Scope is record-only, category-level, or project-wide. The research controller diagnoses alternatives, tests an intervention, checks regressions, and returns a revised preview plus a human-readable change summary.

Example: “Characters explain the fear too directly” may justify different examples, a revised scene-planning method, or a dialogue-specific recipe. It does not automatically justify banning supernatural themes. Confirm broad semantic changes with the customer. Each accepted interpretation changes the relevant spec/rubric version.

## Approval object

Bind spec hash, dataset contract, preview manifest, generation policy, evaluator bundle, eligibility records, authorized purpose, quantity, budget authorization, approval identity/time, and expiry. Customer review need not reveal proprietary prompt text; the bound policy is still auditable internally and its deliverable implications are visible.

Subsequent material changes invalidate affected approval scope. Security or legal revocations can stop the order regardless of approval. Customer reapproval cannot revive a prohibited provider use.

## Sample-size policy

Do not define pilot size as 0.1% of the requested rows. Size it using important categories, correlation, uncertainty, judge reliability and defect risk. Reserve sample allocation for weak or underrepresented categories. Research budget, preview count and production quantity are distinct fields.

For illustration only, zero detected defects in 100 independent fixed-sample observations yields an approximately 2.95% one-sided 95% upper defect bound under perfect detection and a stable Bernoulli model. It is not a guarantee for creative data or for each category. More samples do not cure a biased evaluator. The production audit plan must state its estimand, sampling design and limits.

[PAGE]
# 14. Production execution and checkpoint assurance

## Admit a frozen policy

Create a ProductionOrder only after independent qualification and current authorization. Start with an early production batch under actual concurrency and provider conditions. Then execute bounded microbatches with per-record and dataset-level checks. Batch size is a resource/failure-recovery parameter; it is not a universal statistical sample size.

Maintain separate counts for attempted, generated, qualified, rejected, quarantined, superseded, and released records. Only currently qualified, non-duplicate records contribute to the delivery target. Repairs retain ancestry and do not inflate accepted counts. If later audits invalidate records, the qualified count and visible progress can decrease.

## Checkpoints

Run record checks and rolling batch audits, plus reviews at 25%, 50%, 75%, 85%, and final target completion. Percentages refer to accepted target quantity. Add early and event-triggered gates for failure spikes, provider/model drift, unusual refusals, cost overruns, missing coverage or evaluator disagreement. Do not wait for a quarter of a large order to detect a systemic error.

A checkpoint is identified by order, policy version and threshold. Crossing triggers it once; invalidation can reopen its qualification state. Generation beyond a checkpoint has a bounded in-flight allowance. Already running calls may complete, but their artifacts remain quarantined until the gate passes. This avoids an unbounded “pause” that still spends heavily.

## Dataset-wide assurance

Measure cumulative, recent-window and category-specific outcomes. Check premise repetition, near-duplicates, shared-source leakage, length/style collapse, cross-modal alignment and quota satisfaction. Exact counts and coverage are computed from the manifest, not from an LLM summary.

Inspect random accepted records for missed defects and sampled rejected records for false rejection. Adaptive risk sampling is useful operationally, but its results cannot be represented as an unbiased population defect estimate unless the sampling design supports that inference.

## Allowed actions

Continue; replenish a deficient category under approved rules; repair and reverify; quarantine a route; pause for research; request reapproval; or stop with explicit partial status. Never lower a mandatory threshold to meet the order count. Releasing a partial order requires a separate scope agreement and evidence report.

Final release freezes shard/assets and manifests, checks integrity and rights again, publishes a signed/digest-bound release record, and exposes an eligible export. Publication is an explicit transaction/state transition, not the side effect of the last worker finishing.

[PAGE]
# 15. Statistical claims and quality economics

## Separate operational monitoring from statistical certification

Operational alerts may monitor heuristic patterns, trends and judge disagreement. Statistical claims require a declared population, sampling frame, sampling method, confidence procedure, error definition, and known evaluator limitations. Do not convert an LLM’s self-reported confidence into an accuracy guarantee.

For fixed samples with zero detected defects under independent identical Bernoulli trials and perfect detection, the one-sided 95% upper bound is 1 - 0.05^(1/n). It is about 2.95% at n=100, 0.99% at n=300 and 0.30% at n=1,000. These are mathematical examples, not recommended universal pilot sizes.

Repeatedly checking ordinary fixed-time intervals and stopping when favorable invalidates their ordinary interpretation. For audits of a frozen finite dataset, consider a validated without-replacement confidence-sequence implementation. Its assumptions must match the audit design; it is not a license to pool changing-policy generations as one stable process. [S10]

For new policy epochs or changed judges, segment evidence. Group-correlated records need group-aware uncertainty analysis. Testing many requirements and picking only favorable findings also requires an explicit multiplicity policy. Stop publication of statistical certification until that policy is reviewed and tested; report descriptive evidence instead.

## Economic decisions

Track research cost separately from production delivery cost. Production cost includes model calls, verification, discarded attempts, repair, storage, transfer, expert review and allocated operating costs. Estimate accepted-record cost by category and recipe; disclose uncertainty when yield is unstable.

The controller selects feasible quality/coverage options before optimizing cost. A cheap record failing the task has no accepted-record value. An elaborate swarm that costs more without better fresh-task evidence is not automatically preferred.

## Budget reservation protocol

Before scheduling paid work, atomically reserve a conservative operation limit against the project budget. Track committed cost, outstanding reservations and unresolved liabilities. Admission requires their total plus the new reservation to remain within authorization. Reconcile with provider receipts; release unused reservation only when exposure is resolved. Retries consume reservations too.

If the provider cannot bound or report spend reliably, admit it only under an explicit risk ceiling and operator-approved policy. A timeout does not erase possible cost. No negative budget or “refund on cancellation” is assumed before confirmation.

Pricing, margins and commercial guarantees remain unvalidated business decisions. Instrumentation is mandatory now; invented profitable unit economics are not.

[PAGE]
# 16. Failure semantics, idempotency, and recovery

## One policy does not fit every error

| Failure class | Required handling |
|---|---|
| Transport/rate limit | Bounded backoff with jitter, admission checks, provider-aware retries |
| Unknown provider outcome | Mark UNKNOWN_OUTCOME; reconcile receipt/job status before resubmission |
| Structural output defect | Bounded meaning-preserving repair when allowed; revalidate all affected checks |
| Semantic/creative defect | Diagnose, reject or use an approved alternative; do not “retry until lucky” indefinitely |
| Evaluator failure/disagreement | Distinguish error/uncertain from content failure; retry evaluator or adjudicate |
| Authorization, rights or safety failure | Fail closed; no routing around restrictions |
| Partial batch/worker crash | Resume from per-record ledger and artifact receipts; do not duplicate the entire batch |
| Budget exhaustion | Stop new side effects; preserve completed evidence; request explicit additional authorization |

Temporal workflows must be deterministic; nondeterministic model calls and I/O belong in activities. Activities can be retried, so application/provider idempotency remains essential. Temporal does not create exactly-once external effects. [S1, S2]

## Stable identities

Assign a logical operation ID before the call, separate from its attempt ID. Persist the intent and reservation before dispatch. Use provider idempotency keys when supported, and record external job IDs. A unique constraint prevents duplicate acceptance or duplicate release publication even when a webhook or activity repeats.

Object writes use scoped deterministic destinations or content-addressed staging with explicit promotion. Validate bytes before publishing the manifest. An orphan artifact is recoverable or garbage-collected by policy; it is not proof that the corresponding business operation succeeded.

## Cancellation

Stop new admissions, request cancellation of external jobs, mark results arriving late as quarantined, reconcile spend and then close. A cancelled batch does not delete audit history. Unknown provider outcomes remain liabilities until resolved or explicitly bounded under the incident policy.

## Recovery and workflow changes

Version workflow code, replay-test historical event fixtures, and migrate active workflows intentionally. Do not deploy new control flow into old histories without compatibility checks. Keep workflow histories bounded by batch-level children and continuation policies; store large payloads externally.

Use a transactional outbox for DB-to-execution/event intent. Delivery is at least once; handlers deduplicate by event ID and enforce per-aggregate versions. A reconciliation worker handles orphaned intents and partially acknowledged effects. [S3]

[PAGE]
# 17. Multimodal data foundation and composition

## SampleBundle

Use a shared envelope with stable tenant/project/group identity, payload kind/version, asset references, source ancestry, purpose/rights references, split assignment, recipe/run references, and evidence links. The payload is a discriminated modality/task schema. Do not force audio, video, relational tables and robot observations into a universal prompt/completion string.

Asset metadata includes media type, digest, duration or dimensions, coordinate frame, time base, units, transformations and accessibility. Missing or uncertain metadata is explicit. Avoid large binary blobs in PostgreSQL or workflow/event payloads.

## Intended versus observed

A scenario may request “a shadow crosses the doorway at eight seconds.” That request is not evidence that the generated video depicts it. Store intended event descriptions separately from observed annotations and the checks supporting them. Text descriptions, captions, simulator metadata and actual pixels/waveforms have different evidentiary roles.

Cross-modal links specify which image region, timestamp, audio interval or spatial object an annotation describes. Failed alignment disqualifies the combined record even when each component looks individually acceptable.

## Versioned dataset assembly

Store immutable shards plus a manifest of record IDs, counts, schema references, hashes and split membership. Use JSONL for interoperable text tasks, columnar formats for structured metadata, and separate media assets with manifests. Export profiles may transform the canonical representation; every transformation is versioned and tested.

Group splits before augmentation. Derivatives inherit the group identity. Near-duplicate detection, permitted source comparisons and leakage checks operate both within and across splits. Customer test material stays protected, not silently recycled into generation context.

## Change impact and requalification

Track dependencies as typed relational edges. A source restriction, evaluator revision or provider change identifies affected policies, batches, samples and releases. Re-run only the affected checks when valid, but never assume a changed hard gate passed because an old aggregate score was high.

Release content is frozen; corrected outputs create a new release. A revocation overlay can block access to the old release while preserving audit evidence under retention rules. Catalog and export caches must observe current eligibility, not just static manifests.

[PAGE]
# 18. Harness specifications: language and agents

## Language & Reasoning

Inputs include task briefs, authorized references, examples, language/length targets and output schemas. Strategies include grounded generation, formal/executable problem construction, direct creative generation, structured planning and selective revision. These are qualified task capabilities, not interchangeable generic text generation.

For horror scene data, separate scene context from target text. Track character knowledge, scene purpose, subgenre and narrative constraints where they support the learning task. Evaluate format, supplied-fact consistency, requested creative preferences, coverage and repetition. Avoid claims of factual “correctness” for subjective creativity. Do not export speculative hidden reasoning as verified process labels.

For mathematical/code-adjacent tasks, prefer executable or independently checkable outcomes when available. For factual tasks, retain source alignment and uncertainty. The language inspector supports passage-level feedback, brief/output comparison, rubric evidence and preference pairs.

Release gate: supported schemas and scopes pass conformance; judges are calibrated for relevant subjective tasks; protected group splits exist; customer approval and dataset audits pass. Downstream learning improvement remains unmeasured unless explicitly evidenced.

## Agents & Computer Use

Initial output is training/evaluation data for tool use, coding decisions and authorized recorded/executed task traces. It is not deployment of a customer’s agents, application retries or live business automation.

Inputs include versioned repositories/environments, tool schemas, permitted tasks and state observations. A sandbox may execute code or replay controlled tools to establish actual outcomes. Distinguish executed observations from synthetically proposed actions. A fabricated successful trajectory cannot be labeled execution-verified.

Strategies may target tool choice, argument construction, repository retrieval, test selection, recovery decisions and explicit negative examples. Record environment identity, action/result pairs, preconditions, errors and outcomes. Do not treat tool syntax validity as task success.

The inspector shows task state, action, tool result and evidence. Unsafe or unauthorized steps fail regardless of apparent task completion. Untrusted code runs with no control-plane credentials, denied egress by default, and a bounded filesystem/process/resource envelope.

Release gate: reproducible environment references where possible, declared execution coverage, no invented success receipts, task-outcome checks, trace redaction, group-wise split integrity, and sandbox escape/egress tests. Full interactive simulation environments and policy-learning services remain later scope.

[PAGE]
# 19. Harness specifications: images and video

## Images, including image–text

Inputs include scene/task descriptions, permitted source images, label schemas, variation requirements and target visual conditions. Strategies include eligible image generation, controlled static rendering, authorized augmentation and annotation/enrichment. A backend must explicitly declare which labels it can establish.

Keep renderer-derived geometry, human labels and model-generated pseudo-labels distinguishable. A caption does not prove the image contains the asserted object. Segmentation masks and bounding boxes need task-specific alignment checks; creative image preferences need their own review evidence.

The inspector supports image regions, annotation overlays, side-by-side comparisons and feedback tied to exact assets. Evaluate diversity across objects/settings/conditions, repeated compositions, unsupported labels and duplication. Rights/consent for source assets remain mandatory.

Release gate: asset integrity, intended/observed separation, supported annotation evidence, visual-review calibration, cross-split source-group checks and approved coverage. Do not advertise exact labels when only weak pseudo-label evidence exists.

## Video, including video–text/image combinations

Inputs include event/scene briefs, conditioning assets, temporal labels, clip/duration constraints and source permissions. Strategies include eligible video generation, authorized transformations and controlled composition of conditioning data. Each combined recipe declares its alignment obligations.

Represent events as intervals, preserve time-base and frame-rate metadata, and track entity identity when required. A good sampled frame does not establish temporal continuity or event order. Evidence must cover the relevant interval and the quality claim’s scope. Audio-bearing clips need an explicitly qualified audio/video alignment capability.

The inspector supports interval feedback, frame inspection, text-event alignment and playback provenance. Dataset-level checks cover repeated motion patterns, missing event categories, temporal contradictions and correlated clips from one source.

Release gate: decodable complete assets, qualified event/temporal checks, supported duration/resolution ranges, relationship integrity and declared failure behavior. Long videos are not considered supported merely because short clips pass. Generated intent and observed occurrence remain separate fields.

## Shared constraint

High-resolution or long-form media may dominate resource consumption. Task admission uses resource bounds and provenance-aware storage, not unbounded “retry until beautiful” loops. Failed/partial provider jobs are reconciled and accounted for before restarting.

[PAGE]
# 20. Harness specifications: audio and structured data

## Audio & Speech

Inputs include scripts or acoustic-event descriptions, language/accent requirements, speaker permissions, channel/noise constraints and alignment schema. Strategies include permitted synthesis, authorized augmentation, transcript enrichment and controlled conversational examples.

Store intended transcript and observed/aligned transcript separately until checks justify alignment. Speaker identity, timing, sample rate, channel layout and transformations are explicit. Voice assets require documented permissions; synthetic origin does not automatically resolve consent or representation concerns.

The inspector supports waveform/segment review, transcript alignment and speaker intervals. Checks address clipping, missing segments, language/script compliance, pronunciation where assessable, diarization and source-session leakage. Do not equate pleasant sound with a valid transcription dataset.

Release gate: decodable audio, task-appropriate alignment evidence, voice-use authorization, coverage across requested conditions and grouped split integrity. Unsupported language/accent combinations remain unavailable, not silently approximated.

## Tables & Time Series

Inputs include schemas, relational keys, dependency constraints, permitted source statistics/data, time semantics and downstream task intent. Strategies include constraint-aware synthesis, approved statistical generation, relational expansion and controlled anomaly/scenario creation.

Hard checks cover types, required values, referential integrity, units, temporal order and declared business rules. Distributional similarity and downstream usefulness are separate analyses. Plausible-looking rows are not evidence of a correct dependency structure.

The inspector supports schema/dependency review, representative rows, temporal plots and explicit constraint violations. Preserve entity/session groups across splits. Time-series evaluation must respect the agreed temporal split, and interventions must not leak future information into past observations.

Privacy claims require a specific mechanism, threat model and measurement; “synthetic” is not equivalent to private. Aggregate-source constraints and small-group leakage risks remain visible. Release A does not promise causal identifiability or forecasting gains without appropriate experiments.

Release gate: constraint compliance, relational and temporal integrity, documented distribution checks, declared privacy limitations, reproducible transformations and portable export. Existing validation code may be supplied as a sandboxed plugin, but cannot approve itself or bypass privacy boundaries.

[PAGE]
# 21. Harness specifications: robotics/3D and availability

## Robotics & 3D without a simulation product

Release A supports qualified non-simulation data tasks: static 3D assets and spatial descriptions, authorized recorded observations/actions, transformations preserving declared geometry, and annotation/curation with verifiable relationships. This is a real but bounded data capability, not a claim of full embodied policy training.

Inputs carry coordinate systems, units, calibration, sensor timestamps, source permissions and action semantics. A static-rendering path, if used, declares exactly which geometric facts are known. Generated visual appearance does not prove physics, robot feasibility or successful execution.

A proposed action sequence can be delivered only with a label such as “synthetic proposal; not execution-validated,” if the customer contract permits that data class. It must not appear in a success-labeled robot training set. Physically verified synthetic trajectories and sim-to-real claims require the later environment/simulation qualification path.

The inspector supports 3D/spatial review, observation/action tables, synchronized sensor references and calibration metadata. Release requires compatible schema, valid references, geometry/unit checks, source-group splits and explicit evidence class. Missing calibration or unclear action semantics block the affected task rather than being filled by plausible invented values.

## Capability matrix, not a promise of every combination

A published capability entry identifies task, input/output modalities, supported ranges, permissions, evaluator bundle, exporter version and known limitations. Each of the seven families needs a genuine qualified workflow before the all-seven data launch claim. Cross-modal combinations qualify independently.

If a required family cannot meet its bounded data scope, engineering must surface the gap and obtain an explicit scope revision or delay the launch claim. This plan does not silently turn missing modalities into “coming soon” cards while claiming universal availability.

## Shared construction versus separate launch

The first engineering end-to-end slice should use horror/text because it exercises requirements, research, review, approval and production cheaply relative to rich media. Other harness workstreams can use the same contracts in parallel. This is dependency order and integration strategy, not a text-only commercial release decision.

The quality standard is a functioning tested workflow with truthful support limits. The number of folders, models, agents or UI cards is not a launch metric.

[PAGE]
# 22. Plugins, connectors, and customization

## Three distinct extension types

**Connectors** ingest permitted references and export released artifacts. **Plugins** add bounded execution capabilities such as providers, validators, transformation tools or later training backends. **Domain packs** provide versioned schemas, scenario taxonomies, rubrics and permitted research starting points. A domain pack is not a fixed prompt or a copy of another customer’s private configuration.

Each extension declares identity/version, input/output schemas, allowed purposes, network destinations, secret requirements, resource limits, evidence semantics and compatibility tests. Use allowlisted, signed/pinned packages with owner review. Runtime code installation from a project brief is prohibited.

## Execution boundary

Provider adapters run through the shared gateway for eligibility, budgets, rate limits and receipts. Untrusted/custom evaluators run in sandbox jobs with minimal scoped input, no arbitrary tenant data, and no release credentials. Connectors use short-lived scoped permissions where supported. Imported content remains untrusted even when it comes from a legitimate connector.

The first release supports a small qualified extension surface and private integrations, not an unrestricted marketplace. MCP can be an optional adapter at a tool boundary; A2A is not the mandatory internal transport. Typed in-process interfaces and durable jobs are sufficient until external interoperability needs justify additional protocols.

## Customer customization

Customers can customize output structures, allowed sources/providers, coverage, examples, preferences, validation requirements, region constraints, review policy and export destination. The system explains incompatibilities and material costs. They do not need to configure internal prompt searches or researcher swarms.

A private validator contributes evidence under the agreed contract. It cannot relax system requirements or produce an unreviewed “approved” flag. Customization that changes acceptance semantics creates a new spec/evaluator version and requalification scope.

## Maintainability

No customer-specific code fork is the default. Prefer configuration, namespaced schema extensions and typed adapter packages. If a genuinely new scientific capability is required, create a named capability with an explicit owner and tests. Do not hide the implementation in a giant generic workflow JSON blob that bypasses normal review.

Extension failures are isolated and reported as such. A missing plugin, incompatible version, timeout or evaluator error is not a failed content judgment and must not count as quality evidence.

[PAGE]
# 23. Security, privacy, and data lifecycle

## Defense in depth

Use organization/project authorization at every command, object read, artifact URL, search query, background job and export. Enforce PostgreSQL row-level policies with restricted application roles. PostgreSQL documents that superusers/BYPASSRLS roles and usually table owners bypass row security; tests must use actual production-equivalent roles, not assume that enabling RLS is sufficient. [S13]

Keep generation, evaluation and release credentials separate. Use service identities and explicit permission scopes even when one human initially holds several operational roles. Record self-review exceptions where independent human review is unavailable; do not claim dual control that does not exist.

Untrusted code has bounded compute, filesystem and process privileges; denied egress by default; no cloud metadata or container-socket access; and no shared writable volume with the control plane. Provider calls go through an authorized egress path. Test prompt-injection attempts in uploaded references and generated content.

## Privacy boundaries

Tenant-private data stays private by default across samples, embeddings, caches, prompts, research results and future adapters. Cross-tenant research reuse requires an approved provenance/purpose policy. Metadata can also be sensitive. Do not rely on hashing alone as anonymization or leak dataset existence through cross-tenant deduplication.

Telemetry stores IDs and operational attributes by default; full payloads reside in access-controlled evidence artifacts only when required. Redact secrets and sensitive attributes before export. OpenTelemetry documents mechanisms and limits for handling sensitive data; these are controls to configure and test, not automatic properties of tracing. [S15]

## Retention, deletion and legal holds

Separate transient candidates, accepted datasets, audit metadata and backups into retention classes. Contractual retention durations are unresolved until customer and legal requirements are known; no universal duration is invented. Deletion traverses lineage, caches, indexes and exports we control, records completion/limitations, and respects valid legal holds.

Past customer downloads cannot be erased remotely. Future trained models require a separate remediation policy; deleting a source file does not prove removal of its influence from weights. This limitation belongs in future training contracts from the start.

Security releases, incident handling, and access revocation must work independently of a research controller. A security failure blocks release even when creative-quality metrics are excellent.

[PAGE]
# 24. Observability, reliability, and capacity

## Evidence and operational telemetry

Every job carries tenant/project/order/experiment IDs, policy and evaluator versions, trace identity, operation/attempt IDs, eligibility references and budget reservation IDs. Record known model identity, parameters, input/output artifact references, provider receipts, check results, decisions, errors, latency and cost. Do not claim to possess hidden provider reasoning or exact reproducibility when the provider does not guarantee it.

Monitor accepted yield, false-accept audits, evaluator disagreement, category deficits, repetition, blocked releases, queue age, unknown external outcomes, cost exposure, and research cost per qualified policy. Technical job completion alone is not customer success.

## Failure isolation and capacity

Separate research and production queues, rate limits and tenant quotas. Research cannot starve committed production. Different media/sandbox resource classes get separate pools and concurrency caps. Backpressure and fair admission act before provider rate limits or database capacity are exhausted.

Choose batch and concurrency limits through load tests and resource measurements. No latency, throughput, availability, RPO or RTO is represented as achieved here. Record target commitments only after the deployment profile, customer requirements and costs are known.

## Operational qualification

Before launch, demonstrate restore from database/object-store backups, workflow replay/recovery, provider ambiguity reconciliation, cancellation, duplicate-event handling, tenant isolation, quota enforcement, partial batch recovery and rollback of a bad harness version. Record measured recovery time and data-loss exposure. A backup existing is not evidence that restore works.

Use canary qualification for harness/adapter changes. Existing orders stay pinned to their approved versions or receive an explicit migration. Maintain a capability kill switch and affected-release lookup. A model/provider change creates an evidence-impact review, not an automatic pass.

## Minimal operating roles

Define product/contract owner, harness owner, evaluator owner, security/rights approver, release operator and incident owner. One person may fill several roles initially, but permissions and recorded decisions remain separate. Automated approval handles deterministic gates only; unresolved subjective, legal or high-risk decisions have an escalation owner.

Operational runbooks cover provider outage, escalating cost, judge failure, data leakage, corrupt artifact, discovered duplicate family, failed checkpoint, revoked source and failed restore. Each contains detection, immediate containment, recovery, communication, evidence preservation and restart conditions.

[PAGE]
# 25. Training and compression: standardize now, launch later

## No dependency from data release

The Release A graph ends at DatasetRelease. It must work with training/compression packages absent from the runtime. A data release emits a stable optional event that a future learning service can consume, but no subscriber is required for data delivery.

Define a TrainingRequest, DatasetConsumptionProfile, TrainingRun, ModelEvaluation and ModelRelease as versioned future contracts. Provide sample fixtures and a no-execution compatibility checker now. This tests that the data can be read without scheduling GPUs or exposing an unimplemented product.

## Fields worth preserving now

Dataset releases need task type, schema, permitted training purposes, output/label semantics, source/derivation lineage, group-aware split manifest, evaluation limitations, length/media statistics, required preprocessing, export profile versions and known exclusions. Preference pairs, agent trajectories and multimodal links must not be flattened away by a text-only exporter.

A future TrainingRequest binds immutable dataset references, permitted purpose, candidate model requirements, resource authorization, training recipe, protected evaluation contract and intended deployment conditions. Adapters consume the canonical release through a DatasetConsumptionProfile rather than relying on a harness’s private files.

## Separate future lifecycle

Eligibility → compatible model shortlist → controlled adaptation experiments → held-out model evaluation → deployment-aware comparison → approved model/adapter export. Research findings are workload-specific and versioned. Lower parameter count is not itself compression success, and fine-tuning does not automatically reduce serving cost.

Training intent can influence Release A’s data requirements. Training execution and demonstrated improvement remain later. Do not make hidden student training a mandatory dependency of every data order. Optional external customer evidence can inform later research, with provenance and control limitations recorded.

## Independent launch gate

Before enabling training/compression: demonstrate end-to-end compatible consumption for each advertised task family; checkpoint/restart integrity; protected evaluation; model/provider/license compliance; measured quality and operating constraints; artifact portability; rollback/deletion limitations; and honest economics for the tested deployment.

Do not freeze a universal SFT/LoRA method for every modality. Standardize experiment lifecycle, artifacts, rights and evidence; specialize training backends by model/task. Release B’s public support matrix will be narrower than “every model” unless qualification proves otherwise.

[PAGE]
# 26. Simulation and decisions: extension without scope leakage

## Reserve contracts, not a hidden second platform

Future simulation uses EnvironmentSpec, EpisodeManifest, ObservationActionSequence and SimulationEvidence records. These declare environment/version identity, initial conditions, actions, observations, timestamps, outcomes, stochastic settings, calibration and intended use. They can reuse SampleBundle and EvidenceRecord without making the initial data pipeline depend on a simulator.

A future SimulationAdapter exposes reset/step/observe or an equivalent batch episode contract, resource limits, checkpointing, determinism limits and safety constraints. The precise environment execution strategy remains a later product-design decision. Do not implement “generic simulation” now under the name of a data harness.

## Shared foundations

Identity, source permissions, artifacts, budgets, orchestration, evidence, approval, plugins and release semantics are reusable. Dynamics validity, environment calibration, physical plausibility, policy rewards and real-world transfer require specialized methods. A simulator state flag is not automatically evidence that a rendered observation makes the event perceptible.

## Decision API

The earlier Decision API product is deferred from Release A. Decision-oriented training records can exist in Tables/Time Series or Agents when qualified, but generating such data is not the same as operating a live decision service. Online decisions, action authorization and operational actuation need their own later serving and assurance contracts.

## Prevent future-service coupling

No Release A workflow imports future simulation or training packages. No database trigger assumes a model will be trained after a dataset release. No public success state requires a future consumer. Unknown event types are safely ignored or routed to a versioned handler; breaking schema changes fail closed rather than silently corrupting outputs.

Keep extension contracts minimal and motivated by actual current data fields. We are not trying to predict every robotics or RL API. Add new payload variants compatibly where possible and create new major schemas when meaning changes.

## Benefit of this decision

The company preserves its longer-term platform thesis while avoiding simultaneous scientific and operational commitments across data, training, model serving and simulation. This reduces the first delivery surface. It does not prove profitability or demand, which still require real customer outcomes.

[PAGE]
# 27. API, event, and versioning contracts

## Initial public resources

| Endpoint family | Semantics |
|---|---|
| POST /v1/projects; /spec-versions | Create draft project/spec; validation only; no paid generation |
| POST /v1/projects/{id}/research-authorizations | Record explicit research permission, bounds and expected version |
| GET /v1/projects/{id}/status | Business state, blockers, qualified progress, current action required |
| GET /v1/previews/{id}; POST /feedback | Exact versioned samples and scoped review; no implicit production authorization |
| POST /v1/production-orders | Approve/authorize bound policy and quantity; reject stale or incomplete evidence |
| POST /v1/orders/{id}/cancel | Request cancellation; distinguish requested from confirmed |
| GET /v1/dataset-releases/{id} | Manifest/report plus current eligibility; access checks on every read |
| POST /v1/dataset-releases/{id}/exports | Idempotent scoped export job; destination validation and receipt |

No training, compression, simulation or decision endpoints are advertised in Release A. Administrative evaluator/policy/plugin operations use separate restricted interfaces, not customer API shortcuts.

## Event envelope

Every event includes event_id, event_type, schema_version, tenant_id, project_id, aggregate_id, aggregate_version, correlation_id, causation_id, occurred_at and a typed payload/reference. Never embed secrets or unbounded media. Emit domain events through the outbox only after a successful transaction. Consumers deduplicate; ordering assumptions are per aggregate, not global.

Events include SpecApproved, ResearchCompleted, PreviewPublished, FeedbackReceived, PolicyQualified, ProductionAuthorized, BatchQualified, OrderHeld, ReleasePublished, ReleaseEligibilityChanged and ExportCompleted. Future consumers may subscribe to ReleasePublished without changing the producer’s completion semantics.

## Compatibility and concurrency

Use explicit schema versions, additive optional fields where meaning is unchanged, and contract tests for old readers. Reject unknown mandatory variants. Canonicalized semantic configuration is hashed for approval; timestamps or irrelevant display text should not unpredictably change that hash. Define canonicalization and test it before relying on digests.

Mutation commands require idempotency keys scoped by tenant and operation. Reuse with different payload yields a conflict, not a second operation. Version checks protect against stale approvals. Errors distinguish validation, unsupported capability, authorization, stale version, budget, provider unknown outcome, evaluation uncertainty and internal failure.

Paginated lists use stable cursor semantics. Exports use access-controlled short-lived artifact links and current eligibility checks. Webhooks carry authenticated signatures, replay protection and idempotency identifiers; avoid turning export destinations into unrestricted server-side URL fetches.

[PAGE]
# 28. Worked example: 10,000 horror records

## Illustrative setup, not an experiment result

A customer requests scene-writing records for future small-model adaptation. The contract defines brief/context → target scene, permitted references, length and content constraints, export format and accepted-record quantity. Training is not executed by Release A.

For illustration, coverage targets are 4,000 psychological-tension scenes, 3,000 dialogue-driven scenes, 2,000 suspense/setting scenes and 1,000 targeted scene-rewrite examples. The categories must be made mutually exclusive for counting or use a declared multi-label quota rule. These numbers are examples of a customer plan, not recommended market defaults.

## Research and review

The system screens eligible model/recipe candidates using matched briefs, qualifies the judges, and investigates promising combinations. It does not assume OpenAI, Anthropic or a named open-weight model is legally or scientifically suitable. It retrieves permitted prior horror evidence and verifies transfer to this customer’s lengths and preferences.

A calibration set resolves preference ambiguity. A representative preview might contain 100 records distributed across the four categories. That preview count does not determine final qualification sample size. The customer flags over-explained dialogue; feedback is scoped, interventions are compared, and a revised preview plus fresh qualification evidence is produced.

## Production approval and route allocation

Suppose two recipe families qualify for different categories. Their actual model identities, routing ranges and evidence are bound to the policy. The example does not assign fictional scores or declare a provider winner. The customer authorizes the order and spending ceiling; release authority checks the policy/approval versions.

Production begins with a bounded early batch, then microbatches. Checkpoints occur as qualified counts cross 2,500; 5,000; 7,500; 8,500; and 10,000, in addition to rolling/event audits. In-flight exposure is bounded. If the 5,000 checkpoint reveals repeated premises, affected records are quarantined and the current qualified count drops. The system repairs/replenishes only under qualified rules or obtains reapproval for a material change.

## Delivery

The release contains 10,000 currently qualified records under the stated counting rule, checksums/manifests, split/group information, rights and provenance, quality/coverage evidence and limitations. It does not claim that a small model improved merely because the dataset passed checks. A later training service can consume this same release without altering its historical content.

[PAGE]
# 29. Architecture decision register

Decisions below are frozen for the first implementation. Reopening requires a recorded trigger, comparison and migration plan; empirical parameters remain configurable.

| ID | Decision | Revisit trigger |
|---|---|---|
| ADR-01 | Data/evaluation first; training/simulation later | Explicit founder scope change |
| ADR-02 | Preserve seven qualified data families | Evidence-backed, explicitly approved scope revision |
| ADR-03 | Monorepo, modular control application | Independently owned release cadence with demonstrated coupling cost |
| ADR-04 | Separate worker/security classes, not one service per agent | Workload or isolation evidence requiring another boundary |
| ADR-05 | Typed harness protocol and registry | Schema/behavior requirements not expressible compatibly |
| ADR-06 | Qualified generation policy is production unit | A superior tested abstraction with migration path |
| ADR-07 | Bounded coordinator; specialists on justified tasks | Controlled experiments establish another orchestration policy |
| ADR-08 | Joint model/recipe qualification | Evidence that simpler selection meets goals at lower total cost |
| ADR-09 | Evaluator independence and protected test access | Never waive; implementation can improve |
| ADR-10 | Separate calibration, preview and qualification sets | Only a validated alternative preserving evidence integrity |
| ADR-11 | Customer feedback is scoped/versioned | Never silently broaden feedback |
| ADR-12 | Approval binds hashes, rights, quantity and budget | Never allow stale approval; improve schema compatibly |
| ADR-13 | Per-record + rolling + milestone + event audits | Task-specific validated audit redesign |
| ADR-14 | PostgreSQL business authority and object artifacts | Measured scale/residency limitations |
| ADR-15 | Temporal for durable execution | Demonstrated unmet operational/contract needs |
| ADR-16 | Outbox + idempotent handlers + reconciliation | Different transport only with same guarantees |
| ADR-17 | MLflow as adapter, not approval authority | Integration may change; ownership does not |
| ADR-18 | AWS managed-container reference; no initial K8s/Kafka | Measured scheduling/fan-out/operations need |
| ADR-19 | Purpose-aware model/source eligibility before work | Never waive; legal contract updates alter admissible set |
| ADR-20 | Tenant-private learning and evidence by default | Explicit authorized reuse policy |
| ADR-21 | Minimal future training/simulation contracts | Real consumer requirements justify additions |
| ADR-22 | Cross-modal compositions qualify independently | Never infer alignment from separate modality passes |
| ADR-23 | Budget reservations include unknown exposure | Never treat timeout as zero cost |
| ADR-24 | Immutable releases with mutable eligibility | Never erase history to hide a defect |

Implementation details and rationale appear in the associated chapters. The handoff pack contains an expanded register with consequences and tests. The register is not a claim that all decisions have been empirically proved optimal.

[PAGE]
# 30. Implementation order and exit gates

## Build in dependency order; launch by qualification

| Workstream | Deliverable | Exit evidence |
|---|---|---|
| 1. Contracts and authority | Schemas, state rules, tenant/role model, artifact identity, outbox and budgets | Invalid approvals, duplicate commands and cross-tenant operations are rejected |
| 2. Vertical integration slice | Fake provider + horror/text workflow through review and release | Full recovery/cancellation/reconciliation works without paid providers |
| 3. Research/evaluation spine | Candidate experiments, evaluator calibration, feedback revisions, fresh qualification | Search cannot access sealed tests or self-approve; results trace to immutable inputs |
| 4. Seven harness packages | Real bounded capabilities and inspectors; qualified adapters | Per-harness and composition conformance; honest availability matrix |
| 5. Production assurance | Microbatches, quotas, checkpoints, evidence reports and exports | Injected drift, duplicate records and audit failures hold release |
| 6. Operational qualification | Security, load/cost tests, restore, incident drills and support | Measured limits; no unresolved critical release blockers |
| 7. Future-interface compatibility | Dataset consumer fixtures and future contract validation | Data release succeeds with all future runtimes absent |

Workstreams can overlap after contracts stabilize. Text is the integration reference, not the only advertised modality. Code-generation agents must implement one bounded work package at a time with tests and review; do not ask them to generate the entire company in a single pass.

## Required acceptance families

Contract/schema compatibility; approval/version races; tenant/storage/search isolation; outbox duplication and crash recovery; provider unknown outcomes; budget concurrency; cancellation and late results; evaluator error/uncertainty; sealed-test access; category quotas and deduplication; composition alignment; plugin isolation; artifact corruption; restore; revocation and exports; future-consumer absence.

Each has negative controls. For example, intentionally replay the same accepted-record event and verify the target count does not increase. Intentionally change the policy after preview approval and verify production admission fails. Intentionally inject a judge error and verify it does not count as pass.

## Definition of done

A workflow is done only when its supported scope, operating limits, customer-visible states, evidence, recovery, permissions and costs are inspectable. A green unit-test suite alone does not qualify a scientific capability. Conversely, attractive sample outputs do not qualify distributed-system behavior.

No launch date, staffing plan, cloud bill, customer acquisition rate or profit claim is invented here. Those need measured capacity, available resources and actual commercial evidence.

[PAGE]
# 31. Research qualification, risks, and remaining decisions

## Highest-value comparisons

Compare joint model/recipe search with model-first selection; qualified portfolios with the strongest single qualified recipe; selective repair with universal rewriting; bounded specialists with a single controller; warm-start with fresh research; calibrated judges with generic judges; and fixed versus risk-aware audits under declared inference conditions. Use matched task distributions and comparable total budgets, with fresh confirmation and negative results preserved.

Release A evaluates data-quality and research-efficiency claims. Student-aware selection and compression claims remain Release B research, not an undeclared first-release dependency. A controlled comparator is scientific discipline, not a low-ambition commercial baseline.

| Risk | Response and evidence required |
|---|---|
| Evaluator gaming | Independent tests, order-blind comparisons, accepted/rejected audits, query-budget controls |
| Attractive but repetitive dataset | Group-level novelty, category coverage, corpus-level audits, weak-slice reporting |
| Teacher-output restrictions | Purpose-aware contractual eligibility before generation and export |
| Overlarge initial multimodal surface | Bounded support matrix; shared interfaces; explicit no-go for unqualified combinations |
| Unknown external effects/cost | Intent receipts, reservations, reconciliation, bounded in-flight work |
| Confidentiality lost through research reuse | Private defaults; provenance and approved reuse policy |
| Premature “moat” claim | Demonstrate reusable research savings and qualified output improvements across projects |
| Infinite design/research loop | Architecture freeze, research ceilings, stop conditions and gated implementation work |

## Do not fake decisions requiring outside facts

Customer-specific thresholds, legally authorized provider uses, committed hosting regions, exact runtime versions, realistic capacity, pricing and retention obligations must be established before accepting the relevant work. They are not reasons to reopen the whole architecture, and they are not fields an agent may invent.

## Validation boundary

This dossier reconciles the latest instructions with the historical architecture, compares implementation choices, checks primary technical sources and specifies failure/qualification tests. The companion examples are illustrative specification fixtures. No live model tournament, horror quality study, customer validation, training experiment, load test, security audit or production certification was performed for this document.

The recommended next phase is implementation against these decisions and measured qualification—not another unbounded architecture restart. Changes should be localized through the contract and decision process.

**Final engineering position:** build a complete data business first, preserve the future learning/simulation interfaces, and require evidence before every expansion of capability or claim.

[PAGE]
# Sources and evidence boundaries

## Internal authority

**U1.** Latest founder instruction in this conversation: first release synthetic data/evaluation; standardize training/compression now and release training/simulation later. This is the controlling product-scope decision.

**U2.** Earlier conversation clarification: outcome-oriented customer projects; internal research over model/prompt/strategy combinations; previews and feedback before bulk production; customers own their applications, agents, routing and retries.

**U3.** Magnetron_Production_Architecture_v2.docx / .pdf, 2 November 2026. Reviewed as historical context. Initial all-pillar launch clauses are superseded. Contract, provenance, independent assurance and recovery principles are retained where consistent with U1/U2. Prior validation-kit claims were not re-run or treated as proof of this design.

## Primary technical references, checked 6 November 2026

[S1] Temporal. Workflow Definition — deterministic workflow execution, activities and versioning.
https://docs.temporal.io/workflow-definition

[S2] Temporal. Activity Definition — retries and idempotency; external effects remain an application concern.
https://docs.temporal.io/activity-definition

[S3] AWS Prescriptive Guidance. Transactional outbox pattern — atomic intent publication and duplicate-delivery handling.
https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html

[S4] MLflow. LLM and Agent Evaluation — evaluation datasets, scorers, human feedback and traces.
https://mlflow.org/docs/latest/genai/eval-monitor

[S5] Zheng et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023. Evidence of judge limitations; not a guarantee on Magnetron tasks.
https://papers.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html

[S6] DSPy. MIPROv2 — joint instruction and demonstration optimization.
https://dspy.ai/current/api/optimizers/MIPROv2/

[S7] Agrawal et al. GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning. ICLR 2026. Optimizer precedent; reported benchmarks are not Magnetron results.
https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html

[PAGE]
# Sources / continued

[S8] OpenAI. Services Agreement, effective 1 January 2026, including restrictions and permitted exceptions concerning competing-model development. Review the applicable contract and purpose with qualified counsel; this document is not legal advice.
https://openai.com/policies/services-agreement/

[S9] Anthropic. Commercial Terms of Service, effective 17 June 2025, including section D.4 restrictions. Applicability is contract- and use-specific.
https://www.anthropic.com/legal/commercial-terms

[S10] Waudby-Smith and Ramdas. Confidence sequences for sampling without replacement. NeurIPS 2020. Relevant to properly designed sequential finite-population audits, not blanket certification of an adaptive generation process.
https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html

[S11] AWS. Amazon ECS security considerations for when to use Fargate — task isolation characteristics.
https://docs.aws.amazon.com/AmazonECS/latest/developerguide/security-fargate-ec2.html

[S12] AWS. Amazon ECS task definitions for GPU workloads — supported EC2-backed GPU execution model.
https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-gpu.html

[S13] PostgreSQL. Row Security Policies — enforcement and bypass behavior.
https://www.postgresql.org/docs/current/ddl-rowsecurity.html

[S14] Pydantic. JSON Schema — generated validation/serialization schema capabilities.
https://pydantic.dev/docs/validation/latest/concepts/json_schema/

[S15] OpenTelemetry. Handling sensitive data — redaction approaches and limitations.
https://opentelemetry.io/docs/security/handling-sensitive-data/

## Reading this evidence correctly

External references support particular mechanisms and cautions. They do not prove that the selected stack is uniquely optimal, that a multi-agent approach improves horror data, that all seven harnesses are feasible at a given budget, or that the company will achieve any valuation. Those are engineering selections or hypotheses with explicit validation gates.

All named Magnetron records, state transitions, folder boundaries, policies and examples in this dossier are the recommended company design. None is presented as an existing third-party standard. Future product contracts are intentionally limited to interfaces justified by the initial data product.

**End of decision dossier.**
