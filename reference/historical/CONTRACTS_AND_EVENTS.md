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

# Field-level acceptance semantics to implement

## ApprovalGrant
Required conceptual fields: approval_id, tenant_id, project_id, order_intent_id, principal_id, permission_scope, spec_hash, dataset_contract_hash, preview_manifest_hash, generation_policy_hash, evaluator_bundle_hash, eligibility_record_refs, quantity_authorized, budget_authorization_ref, issued_at, expires_at, approval_state, supersedes_ref and audit_ref. Explicit nullable/not-applicable values are allowed only where the schema defines them. Never default a missing budget or role to unrestricted.

The final API/schema phase must define exact types, canonicalization, size limits, enum compatibility and hash material before implementing consumers. Approval digests exclude only documented non-semantic display fields; unit tests must detect every material configuration change.

## GenerationPolicy
Required semantics: policy/version identity; qualified task and category scopes; eligible recipe refs; routing rules and allowed rebalance bounds; mandatory checks; evaluator bundle; selection/repair limits; audit plan; budget/exposure bounds; dependency versions; qualification evidence; expiry/invalidation policy. Planned and qualified policies are distinct states. A planned policy cannot admit production.

## SampleBundle
Required semantics: record/group identity; task/payload schema version; typed input/output asset refs; intended and observed metadata separated; source/derivation refs; purpose/rights refs; split assignment; generator/recipe/attempt identities; evidence refs; current qualification state. Record and derivative identities remain separate. A repair cannot silently overwrite the original.

## DatasetRelease
Required semantics: release/version identity; tenant/project/order identity; immutable manifest; record counts under an explicit counting rule; shard/asset hashes; schema/export profiles; split/group manifest; qualification/coverage reports; usage restrictions; release approval; eligibility state and revision; known limitations. Evidence references identify measured scope rather than implying universal quality.

These are implementation requirements, not already implemented endpoints or an exhaustive machine-readable OpenAPI file. Contract-first workstream 1 must produce strict schemas and compatibility tests before feature work.
