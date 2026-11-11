# ADR-002 — Project isolation, checkpoint improvement and MLflow

7 November 2026. Founder approved the application flow and requested implementation plus dataset improvement. This authorizes local code and authored-fixture verification, not cloud deployment, provider spending or private-data transfer.

## Decision

One internal account can own multiple projects. Each project has explicit membership and its own requirements, sources, artifacts, checkpoints, feedback, research and tracking context. Account membership does not substitute for project membership. No cross-project retrieval, cache reuse, dataset joins or private research inheritance is enabled. Even two projects owned by the same person cannot reference one another's checkpoint through their API scope.

Add **Improve a dataset** beside the primary **Create a dataset** entry. Both ultimately use the existing research → preview → scoped feedback → fresh qualification → bounded production → independent release lifecycle. Improvement starts from an immutable checkpoint rather than an empty data specification. It adds diagnosis, an explicit change manifest and before/after validation; it does not become an application workflow service or a training runtime.

Existing datasets and Magnetron releases use the same checkpoint contract. Never edit released bytes in place. A new version references its parent and records stable row identities, source-group/split lineage, accepted/rejected changes, evidence and rights. Removing a row from a new export preserves its tombstone and original history; quarantine preserves bytes but excludes the row from export. Neither operation is a privacy-deletion claim. Retention/deletion must later traverse controlled derivatives, caches, storage and backups under the agreed policy.

MLflow remains an **optional internal projection** of canonical experiment/evaluation events. It is not the project state machine, dataset source of truth, permissions service or release authority. PostgreSQL owns operational authority; R2 owns immutable artifact bytes. Outbox consumers may export approved metadata to MLflow after canonical commit. Initial local adapter excludes raw samples, prompts, protected targets and customer text. A tracking outage leaves pending export events and cannot pass a missing evaluation gate.

## Two continuous-improvement loops

1. **Customer dataset loop:** current checkpoint → outcome/rights → diagnosis and defect taxonomy → controlled interventions → representative before/after preview and scoped feedback → fresh qualification/regression checks → independently bounded production approval → audited add/update/remove/quarantine → new checkpoint/release. Repeated cycles start from the current version. A historical version can be inspected but cannot silently replace the current head.
2. **Magnetron method loop:** versioned prompt/input construction, skills, context selection, routing, repair and evaluator hypotheses → controlled comparisons on authorized development groups → fresh-case qualification → regression review → version promotion. Existing projects remain pinned. No private project data or feedback is automatically pooled, even within one account.

Initial execution is **manual and explicitly admitted**, not perpetual auto-editing. Later scheduled cycles require scope, frequency, ceilings, expiry, cancellation and admission limits; the existing Cloud Tasks/outbox architecture can dispatch bounded runs. No new scheduler vendor, always-on MLflow server or inference service is introduced.

## Current implementation boundary

React/TypeScript/Vite application + FastAPI/Pydantic/SQLAlchemy local service; immutable local artifact adapter; checkpoint/row preconditions; project-scope checks; compare-and-swap head advancement; plan revisions; command replay protection; canonical outbox; actual local MLflow SDK projection. Fixture operations use no paid provider or budget grant. Structural checks never establish semantic qualification.

The current machine's Docker PostgreSQL engine was unavailable. Local SQLite verifies application behavior only. Alembic includes a PostgreSQL RLS migration draft with transaction-local account/principal context and FORCE ROW LEVEL SECURITY. It is **unqualified and not applied to Neon**. Restricted-role PostgreSQL tests, migration review, membership bootstrap, pooled-context cleanup and concurrent transaction tests remain Gate 3 requirements. Runtime roles must not own protected tables or have BYPASSRLS. Do not promote the local demo identity to Firebase production auth.

Firebase identity, protected ingestion, R2 transport, Cloud Tasks dispatch/recovery, real spend reservations, semantic research, calibrated evaluators, fresh qualification, independent production release and all seven-family qualification remain subsequent work. Real production is unavailable in this increment.

## Alternatives and trade-offs

- **Edit the current dataset:** simpler UI, loses reproducibility and invalidates approvals invisibly. Rejected.
- **Treat a diverse sample as whole-dataset certification:** cheaper apparent validation, invalid inference and hidden rare defects. Rejected. Use sampling for diagnosis plus explicit fresh evidence and affected-population checks.
- **Use MLflow as business authority:** adds competing editable state and makes tracking availability part of release. Rejected; project-scoped diagnostics are replaceable.
- **Share data between all account projects:** convenient reuse, violates the requested isolation. Deferred until explicit sharing grants bind source, destination, purpose, revocation and derivative lineage.
- **New workflow/compute vendor:** unnecessary. Keep on-demand Cloud Run/Jobs, application-owned PostgreSQL state/outbox, Cloud Tasks, Neon and R2.

Costs: no cloud resources, external inference, remote tracking or private uploads. Dependencies downloaded from public registries; all test data authored. Orphaned immutable local blobs after a failed transaction are possible; a future scoped garbage-collection policy must respect references/retention.

Revisit when real workload evidence justifies sample selection complexity, recurring runs, project sharing, remote MLflow, or material artifact scaling. Each requires explicit qualification and applicable scoped approval.

## Sources inspected

- [MLflow tracking architecture](https://mlflow.org/docs/latest/self-hosting/architecture/tracking-server/) and [client API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.client.html): replaceable tracking metadata and local SQL store, not business approval semantics.
- [MLflow evaluation datasets](https://mlflow.org/docs/latest/genai/datasets/): supported evaluation mechanics; SQL backend requirement. This increment does not upload raw evaluation datasets.
- [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html): bypass/owner behavior and policy enforcement. Local SQLite results do not verify it.
- [Grouped splitting](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html): groups differ from individual samples. No scikit-learn dependency was added; the local selector is deterministic diagnostic coverage, not a probabilistic estimator.

Latest founder instruction governs the feature addition; 02_CURRENT_DECISIONS.md and compatible research/contract documents govern unchanged architecture and release boundaries.
