# Magnetron

Latest local review: [offline evidence hardening](docs/OFFLINE_HARDENING_REVIEW.md). Exact verifier sums/JSON transport, need-bound source annotations, nested DOCX omission rejection and parser-version eligibility corrections preserve existing isolation and release gates. Earlier readiness records are evidence for their recorded source cutoffs, not automatic current approval after an engine/parser change.

Newest local increment: [document ingestion, bounded RAG and reviewed custom verifiers](docs/DOCUMENT_RAG_VERIFIER_READINESS.md). Binary parsing runs in a separate pinned networkless operator container; missing-page transcripts and source approval stay explicit. Custom criteria use a closed DSL, versioned controls and exact activation, with no executable plugin or scientific qualification shortcut. Live calls remain disabled.

Current local increment: [seven-family creation and evaluation](docs/LOCAL_CLOSURE_READINESS.md), [internal decisions and handoffs](docs/AGENT_COORDINATION.md), and [live integration/approval gates](docs/LIVE_INTEGRATION_APPROVALS.md). Create dataset now has a connected authored workflow for each family, portable review delivery and a handoff to semantic improvement. Scientific qualification and production activation remain separate.

The refined Studio landing (01) is locked. The founder approved application implementation with isolated account projects, MLflow tracking, existing-dataset improvement and flexible configuration. The local app includes a connected creation workflow with durable requirements, grants, budgets, tasks, receipts and fixture delivery. Sources & context now prepares private text/Markdown documents, reviewed evidence snapshots and bounded lexical retrieval before creation research or improvement diagnosis, with separate fixture search scopes and row-gap research queues.

Local evaluation now includes a **separate constrained container worker** for actual multi-file Python and JavaScript behavioral checks, recorded-speech/reference metrics, natural-photo/video decoding and previews, and bound reviewer observations. The API never runs uploaded programs. Media integrity and local reviewer agreement cannot remove the scientific content hold. See [local evaluation readiness and commands](docs/LOCAL_EVALUATION_READINESS.md) and [ADR-010](docs/decisions/0010-local-isolated-evaluation.md). Live provider calls, cloud activation and production qualification remain disabled/pending.

**Local verification, not a production-ready product.** The app now includes task-aware semantic improvement, four bounded advanced paths per harness family, actual local media/state/geometry checks, resumable audits, source-claim annotations and reviewed child checkpoints. General NLP, speech/code/natural-media/domain qualification, live integrations and production operations remain incomplete. No private documents were transmitted. See [current semantic workflow readiness](docs/SEMANTIC_WORKFLOW_READINESS.md), [remaining work](docs/IMPLEMENTATION_CHECKLIST.md) and [local operations](docs/LOCAL_OPERATIONS.md).

## Run locally

From the workspace root, install the locked public dependencies (no model/provider calls):

```powershell
uv venv .venv
uv pip sync apps/api/requirements.lock --python .venv\Scripts\python.exe --link-mode copy
Set-Location apps/web
npm.cmd ci --ignore-scripts
```

API terminal, starting from the workspace root:

```powershell
Set-Location apps/api
$env:MAGNETRON_LOCAL_DEMO='1'
..\..\.venv\Scripts\python.exe -m uvicorn magnetron.main:app --host 127.0.0.1 --port 8077
```

Web terminal:

```powershell
Set-Location apps/web
npm.cmd run dev
```

Open http://127.0.0.1:5187/. Ports 8000/5173 were already in use, so this app uses 8077/5187 without touching unrelated services. The web app proxies its own `/api` requests to the local service. Do not publicly bind this fixture identity. Live mode fails closed; fixture identity refuses PostgreSQL/remote business databases. Local SQLite state/artifacts live in `.local/` when launched with the working directory above.

Run the design server in another terminal for the [current landing](http://127.0.0.1:4173/) and the [original customer-flow reference](http://127.0.0.1:4173/app-flow/).

```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory design
```

## Try the implemented increment

1. Open Support policy edge cases. Load the included eight-row authored fixture if the project has no checkpoint yet.
2. Open Improvement. Enter the intended outcome and diagnosis ceiling; confirm fixture-only rights.
3. Inspect dataset-level structural findings and the four authored row proposals. Accept/reject each direction separately.
4. Run fixture checks. Rejecting removal of the duplicate keeps the candidate held. Changing a decision clears previous checks.
5. After passing checks, explicitly create a **fixture** checkpoint. The service checks the exact plan revision/digest and current parent head; v1 stays immutable.
6. Inspect v2 and the preserved v1; download the real local fixture JSON. Quarantined rows remain in stored history and are excluded from export. No semantic/learning gain is claimed.
7. Create another project. It starts with no sources, checkpoints or inherited improvement state. Account access alone is insufficient for project data access.

The Create dataset view now runs the local creation spine: save a versioned requirement and quantity → explicitly authorize research in fixture units → manually advance one bounded development-worker task → review the authored preview → accept direction → independently authorize fixture production → advance bounded batches → run independent fixture release checks → inspect/download the checkpoint. Development worker controls are separate from the proposed customer interface. Nothing pretends to advance on a timer. Seven families remain in the task contract; only language fixtures execute here.

JSON and JSONL exports follow the saved requirement, and checkpoint pages include a separate manifest download. Fixture units are not currency or actual prices. Real semantic qualification and real production remain unavailable.

## Configure without changing the workflow

`config/development.json` defines a visibly fictional company, fixture adapters and a versioned bounded execution policy. An optional `MAGNETRON_PROFILE_FILE` absolute path selects a trusted profile when starting the API. Project requirements configure deliverable inputs, outputs, constraints, coverage, quantity and export format; they never grant tool/provider/secret access. Changing a requirement or execution-policy fingerprint invalidates affected unfinished work.

`apps/api/magnetron/config.py` rejects fictional company data, fixture identity/providers, local persistence and seeding in production. Merely changing adapter names cannot declare the unqualified composition ready. The offline guard can be run from apps/api:

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.preflight ../../config/development.json
..\..\.venv\Scripts\python.exe -m magnetron.preflight ../../config/production.example.json
```

The production example is intentionally rejected with exit 1. Authentic company details, verified integrations and release evidence remain required before any future authorized deployment. No licensing/credential/billing assumption is embedded in project settings.

## MLflow

`apps/api/magnetron/tracking.py` implements a metadata-only MLflow client adapter. The API first commits authoritative events in its scoped outbox. Optional internal local export is an explicit command, not a permanent tracking-server dependency:

```powershell
# In apps/api; use a project ID shown in the local app URL.
..\..\.venv\Scripts\python.exe -m magnetron.tracking --project PROJECT_ID
```

This writes to local `.local/mlflow.db`. It does not send data to a remote service or start MLflow's web UI. It exports allowlisted IDs/digests/counts/evidence class, excludes raw rows/prompts/targets, records project-separated experiments and tolerates tracking outages through pending canonical events. The application's Evidence screen shows history and optional projection status. MLflow SDK writes and replay were exercised locally; no remote MLflow server is provisioned or qualified.

## Scientific contracts and capability status

The first advanced-workflow implementation adds strict multimodal records, scenario/requirement contracts, alignment contracts and explicit evaluation outcomes. The existing creation fixture now delivers version-bound typed evidence alongside compatible text exports. All seven families have distinct evaluation obligations in a read-only catalog; language is fixture-only and six family runtimes are pending. No scientific capability is qualified.

Local read-only APIs include `/api/harnesses`, `/api/science/schemas`, `/api/projects/{pid}/science` and owner-scoped checkpoint `scientific-evidence`. See [scientific-contract readiness](docs/SCIENCE_CONTRACT_READINESS.md) and [ADR-006](docs/decisions/0006-scientific-contract-foundation.md) for evidence, compatibility and the next increment.

The next increment implements the data-only runtime loader: six pinned authored instruction packages, externally scoped reviews/policy, selected reference sections and phase-specific language fixture recipes. Creation batches capture exact packs and metadata-only audits; changed/revoked bindings stop or quarantine affected work. `/api/projects/{pid}/runtime` is owner-only metadata discovery. Skills cannot grant tools/budgets or load executable plugins. See [runtime readiness](docs/RUNTIME_READINESS.md) and [ADR-007](docs/decisions/0007-controlled-runtime-packages.md). No scientific benefit is inferred from loading instructions.

Research & evaluation exposes project-private authored controls, legitimate inputs, targets, actual local PNG/MP4/WAV observations, narrow checks/unknowns, error controls and scoped feedback. Development controls require explicit fixture consent and a current context snapshot. The new `/api/projects/{pid}/dataset-workflows` creation lifecycle spans seven specialized families and produces advanced checkpoints for the semantic improvement workbench. The earlier language fixture bridge remains available for its saved workflows. These paths do not run real model routes or qualify unrestricted advanced cases.

The shared model-access candidate snapshot is at `config/model_candidates.2026-11-07.json`. All twenty entries are disabled discovery records. The private worker's offline text selector checks task-specific route pins before budget reservation. Strict route, money, and receipt tests use HTTP fixtures. [Routing decision and provider options](docs/decisions/0014-private-worker-model-routing.md) · [Adapter controls](docs/decisions/0008-platform-research-controls.md)

## Semantic improvement and advanced local tasks

Open **Advanced workflows** in a project. Review Sources & context first. In a new project, explicitly load its authored advanced dataset or import authorized `semantic-record-v1` JSON. Inspect actual inputs/targets/media, diagnose development records, review each intervention, run the saved whole-candidate/protected audit, approve the exact local candidate and run the second release recheck. The result is a new immutable local review checkpoint; protected/quarantined data is excluded from its review export. Missing speech/domain/code evidence visibly holds the candidate.

The local worker processes two records per request and can pause/resume with persisted progress; it calls no provider. Changing a decision clears checks/approval. Old audit groups cannot be repeatedly used to tune the plan. For another authored development cycle, the consent-gated control-cohort tool appends distinct protected controls while preserving the earlier data. It rejects replacing real-data qualification with authored controls. Historical studies are labelled separately from the current checkpoint.

Per-row source needs use one bounded top-k/character budget. Owner support/conflict annotations pin exact quotes and claim/input/source versions; they remain assertions, not independent truth. Input programs exclude targets and evaluator-only references. All twenty-eight local paths and their actual limitations are listed in [the readiness matrix](docs/SEMANTIC_WORKFLOW_READINESS.md); they do not solve every full casebook or qualify a commercial capability. [ADR-009](docs/decisions/0009-local-semantic-workflows.md) explains the choices and invariants.

## Verify

```powershell
# In apps/api
..\..\.venv\Scripts\python.exe -m pytest tests -q
# In apps/web
npm.cmd run build
```

Formatting can be checked with `npm.cmd run format:check`. For explicit disposable local PostgreSQL testing, run from the workspace root:

```powershell
.\infra\local\verify-postgres.ps1
```

The runner verifies the exact local Docker context, uses a pinned official image, binds only 127.0.0.1, generates an unprinted process-local password, and removes only its owned temporary container. It never falls back to Neon or another cloud database. Seven PostgreSQL tests passed in the earlier context increment; the latest runtime increment passed 212 local tests with one filesystem-privilege skip, but could not rerun PostgreSQL because Docker's Linux engine was unavailable. See `docs/RUNTIME_READINESS.md`, `docs/SCIENCE_CONTRACT_READINESS.md`, `docs/CONTEXT_READINESS.md`, `docs/PROGRESS.md` and evidence. The HTTP app still refuses nonlocal business persistence with fixture identity. No production security, cloud migration or release qualification is implied by these local tests.
