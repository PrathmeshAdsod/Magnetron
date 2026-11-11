# Scientific contract increment — 7 November 2026

Status: local engineering implementation; all scientific family capabilities remain unqualified.

## Implemented

| Area | Behavior and evidence boundary |
|---|---|
| Requirement/scenario contracts | Task, legitimate input, target semantics, coverage, purpose and pinned rights/oracle references; answerability/abstention labels require an oracle reference. References alone are not oracle calibration or rights grants. |
| Typed records | Versioned text/media/structured/spatial parts; separate learner input, target, reference, annotation and trace roles; groups, coverage, recipe and requirement lineage. |
| Artifact metadata | Project-scoped keys/digests/media types/byte counts/purposes/rights references; bounded text/time/image locators and spatial frames. No remote fetch/decoder or source-verification claim. |
| Composition | Pinned record/part identities, connected typed alignment obligations, project/purpose checks, and a mandatory composition-specific evaluation plan. Valid metadata does not establish actual synchronization or physical consistency. |
| Evaluation | Pass/fail/unknown/error with fail-closed missing checks, binding checks, mandatory failures and honest unknown evaluators. No averaged score or self-declared qualification. |
| Catalog | All seven families and distinct evaluation requirements; language fixture only, six contract-only entries. No dynamic executable registration. |
| Existing creation workflow | Pinned scientific contracts/evaluators in spec/grants; typed evidence captured with each batch; independent reconstruction before fixture checkpoint creation. |
| Compatibility/privacy | Legacy text exports retained; history preserved; stale admission stopped; protected records/findings excluded from review evidence; membership and owner checks. |

## Read-only APIs

- `GET /api/harnesses`: seven-family availability, limitations, evaluation obligations and case IDs.
- `GET /api/science/schemas`: requirement, scenario, data record, evaluation-plan and composition JSON Schemas.
- `GET /api/projects/{pid}/science`: authorized project's current requirement and expected binding.
- `GET /api/projects/{pid}/checkpoints/{cid}/scientific-evidence`: owner-only, development-only typed fixture records and findings. Historical checkpoints without evidence report unavailable rather than infer success.
- Existing creation overview and checkpoint manifest add capability/contract metadata; existing JSON/JSONL row exports remain compatible.

All routes retain the existing localhost-only fixture identity boundary. They do not establish live Firebase, a public API, source permissions or protected-test access for real research.

## Verification record

From `apps/api`, executed:

```powershell
..\..\.venv\Scripts\python.exe -m pytest tests/test_science.py tests/test_execution.py tests/test_context.py tests/test_foundation.py -q --tb=short --maxfail=2 --junitxml=../../docs/evidence/science-contract-tests.xml
```

**140 passed**: 61 new scientific-contract cases plus the existing 79 local tests. [JUnit evidence](evidence/science-contract-tests.xml) and [verification manifest](evidence/science-contract-verification.json). Two existing dependency deprecations remain: Starlette's httpx TestClient bridge and MLflow's SQLAlchemy `noload` usage. No dependency change was made for those warnings.

The tests cover seven-family metadata round trips, fake modality substitution, cross-project/protected references, paths/URLs, coercion, locators/frames, immutability, learner projection, oracle requirements, composition swaps, evaluation layers/missing/error/unknown/failure, unavailable judges, catalog discovery, full fixture delivery, stale/in-flight version changes, evidence tampering, historical compatibility and owner/project/protected-record access.

The additional tests are engineering/contract evidence using authored fixtures. They do not measure retrieval relevance, source support, scientific correctness, media decoding/alignment, generalization, privacy guarantees, downstream utility or real-provider economics.

All thirteen locked landing assets matched their SHA-256 entries. No UI source was changed, so this increment does not claim a fresh visual/accessibility audit. No database schema or RLS policy changed. The exact `desktop-linux` context was verified, but its Linux engine named pipe was unavailable. Starting the installed Docker Desktop app and `docker desktop start --timeout 45` did not make that engine available; the CLI reported the app already running. Therefore this increment did **not rerun PostgreSQL tests**. The seven passing PostgreSQL tests recorded in CONTEXT_READINESS.md remain historical, not new evidence. No cloud fallback or destructive Docker repair was attempted.

## Remaining implementation sequence

1. Policy-controlled extension/recipe/runtime-skill loader: now implemented locally in [ADR-007](decisions/0007-controlled-runtime-packages.md), with current evidence and limits in [runtime readiness](RUNTIME_READINESS.md). This original scientific-contract test record remains historical.
2. Real identity/membership, private artifact and dispatch/recovery integrations with monetary/exposure controls; no activation before scoped account/data/spend approval.
3. Scenario-first input construction and canonical experiment/evaluation ledgers, calibrated judge tools and fresh protected groups.
4. Original-source ingestion, per-scenario evidence/sufficiency, retrieval comparisons and reviewed snapshot evolution.
5. Language scientific reference workflow; then the six specialized runtimes and their evaluators, advanced cases and compositions. All seven remain the initial qualification target.
6. Multimodal customer review/export, dataset-improvement deltas/audits, operational recovery and authorized staging qualification.

These are sequenced engineering tasks, not a promise that every advanced case is solvable or that a schema constitutes an implemented harness.
