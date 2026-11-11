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