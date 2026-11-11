# Platform and research readiness — 7 November 2026

This is an executed local engineering record. It does not qualify Magnetron for public release, scientific claims, customer data processing or unattended real spending. ADR-008 preserves the latest architecture and original acceptance gates.

## Implemented behavior and evidence

| Area | Implemented / exercised | Remaining limit |
|---|---|---|
| Identity and membership | Verified issuer/subject mapping; verified-email bootstrap; exact-email one-use hashed invitations; expiry, revocation, current-owner recheck; isolated projects | Injected verifier HTTP tests only; no actual Firebase login, reviewed production management role or account onboarding UI |
| Artifact storage | Local binary port; explicit R2 SDK factory; content-addressed conditional writes, bounded verified reads, project-key checks and bounded presign TTL | Botocore wire stubs; no live bucket, bucket policy, signed download or retention/delete qualification |
| Dispatch | Canonical outbox delivery records, leases, deterministic task names, explicit Cloud Tasks OIDC identity, private worker checks, duplicate-safe fixture execution, unknown-outcome holds | Tasks SDK request contracts and injected queue tests; no live queue, authenticated Cloud Run request, scheduled recovery or declared operating cost |
| Money | USD/EUR/INR integer micros, atomic ceilings, request binding, finite attempts, duplicate settlement checks, retained unknown exposure; zero-cost settlement does not refund attempts | Local and real disposable PostgreSQL concurrency tests; no invoice reconciliation or production grant UI |
| Research | Project-private sequenced plans/observations/feedback, context prerequisite, group/arm limits, planned/unrun and reported-fixture labels, crafted-error calibration | No optimizer, independently verified experiment observations or automatic scientific promotion |
| Delivery withdrawal | Explicit owner consent; append-only notice; future export blocked; stored checkpoint and row history preserved | Existing downloads cannot be recalled; not byte deletion or a full legal retention process |
| Sources | Received UTF-8 text/HTML original bytes preserved alongside normalized evidence and parser/digests; bounded public HTTPS fetch port with DNS/IP/redirect checks | Fetch is not composed or run; PDF/OCR unsupported; dates/rights/applicability are owner assertions; lexical retrieval remains unqualified |
| Model access | Twenty actual public-catalog IDs stored with dated source and disabled state; strict native OpenRouter route, bounded receipt stream, captured cost/identity, conservative exposure and no automatic retry | MockTransport tests only; all discovery entries disabled; eligibility/terms, live prices, actual route/provider identity and content quality unqualified; LiteLLM/direct modality/async adapters pending |
| Operations | Local snapshot/verify/restore-copy utility, hash/reference/integrity checks, no overwrite or worker activation; actual authored app copy and restore | Local filesystem only; hashes do not authenticate a maliciously replaced manifest; no Neon/R2 recovery, encryption/key-rotation or regional disaster drill |
| UX | Connected Research & evaluation screen; input/target inspection, media, explicit unknowns, controlled-error table, scoped feedback and consent-gated development controls | This is a local development view; no claim that customers configure our internal research machinery |

## Seven distinct controls, seven unqualified families

| Family | Actual local construction/check | Explicit boundary |
|---|---|---|
| Language & Reasoning | Fictional date/window/exception tasks and arithmetic check | Not legal applicability, multilingual reasoning or source-qualified answers |
| Agents & Computer Use | Ambiguous commit/reconciliation tool-state traces and invariants | No real customer tools, arbitrary code sandbox or executed repository patch |
| Images | Actual PNG geometric scenes; pixel-derived count/boxes checked against annotations | No general image synthesis, natural-image judge or licensed entity coverage |
| Video | Actual MP4 moving geometry; FFprobe dimensions/frame count/fps checks | Motion-label support remains unknown; no natural-video temporal/alignment qualification |
| Audio & Speech | Actual PCM WAV tone events; signal-bin/interval checks | No speech/voice identity, diarization or general audio semantics |
| Tables & Time Series | Relational order/accounting records; exact cent/rounding checks | No time-series privacy, causal validity, point-in-time finance or downstream utility proof |
| Robotics & 3D | Static rotation/translation records; numerical and right-handed-rotation checks | No simulation, robot execution, calibrated sensor observations or physical feasibility |

IDs such as `control-I-3-43` deliberately distinguish these controls from the advanced casebook's I1–I4 acceptance cases. Four selectable construction levels do not establish advanced task coverage. All 28 advanced family cases and four bespoke compositions remain qualification work; no bespoke client project has been validated. The existing creation workflow still executes the language fixture bridge; the improvement workflow still uses authored mechanical proposals, not a semantic corpus-repair engine.

## Executed verification

- API full local regression: **262 passed, one skipped**. The skip is actual Windows symlink creation without the required privilege; other path validation tests ran. Raw results: `evidence/current-build/local-tests.xml`.
- Disposable PostgreSQL 18.6: **10 passed**, migration head **0005**, **21 RLS tables**, restricted request role, currency/budget concurrency and fixture creation/dispatch. Evidence: `evidence/postgres-tests.xml`, `evidence/postgres-environment.json`. No Neon database was contacted.
- Focused new-platform/research/model/source checks passed; recovery additions were run after an initial test-schema-name and expected-identity-status correction. No failing check is being presented as a pass.
- Frontend `npm.cmd run format:check` and `npm.cmd run build`: passed. No public hosting or authentication integration follows from the build.
- Connected Chrome, localhost only: rendered research layouts at 1440, 1024, 390 and 320px; no horizontal overflow and no broken research images in those observations. Keyboard target disclosure opened/closed with a visible solid focus ring. Context navigation, persistent feedback, disabled/saving/ready states and explicit development consent were exercised. No console errors/warnings were captured in that tab. This is not exhaustive WCAG certification.
- Browser screenshots: `evidence/current-build/research-desktop.jpg` and `research-mobile.jpg`; machine-readable responsive/browser observations accompany them. Chrome screenshot capture initially timed out on one tab; a fresh tab in the same scoped browser produced actual captures. No blocked capture is claimed as inspected.
- All **13** selected landing source/asset hashes match `design/DESIGN_LOCK.json`.
- Actual local backup and restore-copy: **27 artifacts, 521,738 bytes** each, verified and no workers activated. Copies stay under ignored `.local/recovery/`; no customer material was transmitted.

The full run reports two upstream deprecation warnings: Starlette's HTTPX TestClient integration and MLflow's SQLAlchemy `noload` loader. These did not fail the run; compatibility work remains relevant before a production dependency qualification.

Commands executed from `apps/api` unless stated otherwise:

```powershell
..\..\.venv\Scripts\python.exe -m pytest tests --ignore=tests/test_postgres.py -q --tb=short --junitxml=../../docs/evidence/current-build/local-tests.xml
# Workspace root:
.\infra\local\verify-postgres.ps1
# apps/web:
npm.cmd run format:check
npm.cmd run build
```

## Docker incident and recovery

This run's actual log identified a stale Secrets Engine `engine.sock`. Docker Desktop was stopped; the verified socket-only directory was moved intact to `C:\Users\prath\AppData\Local\docker-secrets-engine.socket-backup-20261107-202830`, and the empty original socket directory was recreated. No images, volumes, containers, settings or secret contents were deleted. Docker's Linux engine then answered **29.9.2** and the PostgreSQL suite ran. The previous unavailable-engine notes remain historical. Do not reset/prune a working engine on the basis of those notes.

## Next acceptance gates

1. Finish local semantic research/improvement engines and the advanced casebook execution/evaluation paths. Add calibrated source applicability/support and fresh protected cases; family-specific direct/async media adapters and cross-modal alignment need actual tests. Unit/fixture controls cannot substitute for this work.
2. Prepare reviewed account-scoped staging composition: exact GCP project/region/identities/network, Neon database/roles, R2 bucket policies, Firebase audience/revocation and managed secrets. Production activation remains rejected. Review IaC before any separately authorized apply.
3. Review specific provider/search routes, data rights/retention, real prices and monetary/attempt caps. Run only separately authorized public-authored smoke tests first; preserve receipts, unknowns and observed identities. No private-data egress or model call occurred in this pass.
4. Execute cloud recovery/callback/late-result, cold-start/load, cost reconciliation, retention/deletion and incident drills; perform independent scientific and release review. Advertise each capability only within its qualified envelope.

Gate 3's local fixture spine has executed evidence. Gates 4–6 are incomplete. No green test count authorizes public deployment or changes that conclusion.
