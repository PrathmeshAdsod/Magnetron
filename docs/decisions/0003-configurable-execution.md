# ADR-003 — Configurable, bounded execution with explicit fixture provenance

7 November 2026. Founder requested continued implementation with scalability, adaptability and customization, permitting temporary fictional company/data for development and requiring genuine information in production. This does not authorize live provider spending, external deployment, private-data transmission or changes to the selected vendors.

## Selected change

Keep the existing Cloud Run/Jobs, Cloud Tasks, PostgreSQL/Neon, R2, Firebase and external-inference architecture. Implement a durable local creation spine using the same project/artifact boundaries as dataset improvement. PostgreSQL is business authority; immutable artifacts hold payloads; an outbox records delivery intent. One worker invocation handles one bounded microbatch. No always-running workflow engine, GPU, inference server, Redis or new vendor is introduced.

Separate two configuration layers:

- **Project requirements:** immutable versions of intended learner input, target semantics, constraints, coverage, quantity and export profile. These are customer-facing deliverable choices, not swarm configuration. Changes invalidate unfinished approvals and stop unstarted work. Historical versions remain.
- **Trusted execution policy:** validated versioned batch/preview caps, fixture row ceiling, lease duration, unit and evaluator version. Composition is injected into the service; it is not writable by customer prompts or runtime skills. The fingerprint binds every admitted workflow. Changing it stops old admission; existing versions are not silently migrated.

Narrow provider, identity and artifact ports isolate external SDKs from the workflow. Only the fixture provider is executable in this increment. An injected Firebase verifier port delegates signature/time/revocation verification to the official SDK callable, pins issuer/audience, requires verified identity and resolves exact issuer+subject to an internal principal. It does not auto-create company membership from email domains. No real Firebase SDK/cloud verification is claimed.

## Authority, budgets and recovery

Research and production have separate explicit ceilings, in **fixture units**, not USD or an invented price. A grant binds principal, project, requirement digest, policy/evaluator fingerprint, preview where applicable, purpose/rights, unit and ceiling. Current approver membership is rechecked. A changed stored ceiling cannot expand the original grant.

Admission commits a budget reservation, work item and outbox event together. SQL conditional updates and check constraints bound total spent+reserved exposure. Short project-row locks serialize project mutations on PostgreSQL while different projects remain independent. Workflow optimistic version checks prevent stale state from overwriting cancellation. Transactions close before provider invocation; results return through a second authority/version/receipt check.

Stable work identities, unique batch offsets and claim tokens handle duplicate delivery. A successful work record is not repurchased. An expired claim or uncertain SDK/receipt outcome remains unknown with possible exposure reserved. There is no automatic retry for possible external acceptance. Cancellation stops queued work; late results are quarantined and actual fixture charges retained. No refund is implied. Provider ambiguity reconciliation and authenticated async callbacks for real external providers remain later work.

Final fixture release independently checks current bindings, complete batch sequence/quantity, artifact hashes, schema, duplicates, group/split structure and metadata coverage, and then conditionally advances the checkpoint head. It cannot waive scientific qualification. Every output remains `authored_fixture_not_qualified`; semantic quality/fresh qualification/downstream gains remain unmeasured.

## Scale and adaptability evidence

Microbatch size and preview count can change through trusted policy without rewriting workflow logic; tests execute alternate batch sizes. Metadata responses use bounded creation history windows. Project membership, project/history and expired-work queries have dedicated indexes. JSON and JSONL exports share canonical checkpoint data. Artifacts/providers/identity are replaceable ports; no arbitrary import paths, plugin scripts, secrets or tool permissions are accepted from project configuration.

These are implemented mechanisms, not a throughput or SLO claim. Account/project-list pagination, large artifact streaming/sharding, fleet scheduling/fairness, tenant/provider aggregate quotas, Cloud Tasks authentication/delivery and real load testing remain required before production scale.

## Genuine production versus temporary development

`config/development.json` is visibly fictional and uses local fixture identity/provider/data. Production profiles reject fictional provenance, fixture seeding/adapters and local persistence. Renaming an adapter to “qualified” is insufficient: production composition is still blocked until actual cloud/identity/evaluator/release qualification exists. No escape flag is provided to declare the fixture service production-ready.

Original company details, authentic integration settings, licensed provider routes and measured capability claims must replace development fixtures through reviewed production setup. Fictional examples may remain only as explicitly approved, labeled documentation examples; no fake customer/logo/metric becomes social proof.

## Alternatives, compatibility and limits

- An unbounded request producing a whole dataset was rejected in favor of durable microbatches.
- Retrying every timeout was rejected because possible cost/execution exposure is not zero.
- Mutable project JSON and hot-edited skills were rejected as approval authority; immutable requirement versions and code-enforced policy are used.
- A generic user-programmable workflow engine was rejected; extensibility is through bounded task contracts and reviewed adapters.
- Migrations now freeze their schema rather than importing mutable future ORM models. This was safe because no production migration had been applied. Local development auto-creates only fixture schema/indexes; production never auto-migrates.

Existing checkpoint/improvement data and the locked landing remain intact. Legacy fixture artifacts remain inspectable; new admission uses the current policy fingerprint. No cloud account or provider credential was used.

## Sources inspected

- [Cloud Tasks delivery limitations](https://docs.cloud.google.com/tasks/docs/common-pitfalls): duplicate/unordered execution motivates durable idempotent consumers; not exactly-once billing.
- [PostgreSQL locking](https://www.postgresql.org/docs/current/sql-select.html), [SQLAlchemy transactions](https://docs.sqlalchemy.org/en/21/orm/session_transaction.html): short scoped transactions; no provider work while holding locks.
- [Firebase ID-token verification](https://firebase.google.com/docs/auth/admin/verify-id-tokens): official SDK verification and project identity; real SDK/certificate/revocation integration is still unrun.

See EXECUTION_READINESS.md for actual test/QA results and remaining gates.
