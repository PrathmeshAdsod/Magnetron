# Local checkpoint/improvement increment — actual evidence

Historical increment record. The latest creation/execution increment, including actual local PostgreSQL checks, is in EXECUTION_READINESS.md. This earlier record is retained to distinguish what was tested at each step.

7 November 2026. Gate 2 flow approved; Gate 3 started and **not complete**. No commercial, scientific, security certification or production readiness claim.

| Claim | Actual result | Evidence / limits |
|---|---|---|
| Service behavior | **28 tests passed**, 2 third-party deprecation warnings | `evidence/foundation-tests.xml`; FastAPI/Starlette httpx deprecation and MLflow SQLAlchemy noload deprecation. No suppressed failures. |
| Type checking and web build | `npm.cmd run build` passed, Vite 8.3.6; 16 modules, static assets emitted | TypeScript 7.0.2, React 19.3.1, locked npm graph; this is not a deployment. |
| Project isolation | Separate same-account project checkpoints; cross-project IDs return 404; missing same-account/other-account project membership denied; reviewer/viewer apply/export denied | Executed service tests. Fixture identity is server-owned, not Firebase. No PostgreSQL security claim. |
| Checkpoint integrity | Baseline retained byte-for-byte; parent-linked v2; exact row preconditions, plan digest/revision and current-head checks; stale competing plan and command key/payload conflicts rejected | Executed tests. Sequential competing-writer behavior tested; actual PostgreSQL concurrency/pooled sessions remain unrun. |
| Protected groups | Selector excludes qualification/sealed groups and derivatives sharing those groups; repair cannot change identity/group/split or optimize protected rows | Executed deterministic tests, including 10,000 authored rows with 500 cap and 20 metadata categories. This proves mechanics, not semantic diversity or efficacy. |
| Validation and holds | Missing rights/extra authority inputs/pending decisions rejected; changing review clears checks; unresolved defects hold candidate; category loss detected; corrupt artifacts blocked | Executed tests and actual browser hold path. Semantic errors remain unmeasured, not passed. |
| MLflow SDK | Real local SQL-backed client projection, five demonstration events; replay did not add runs; outage leaves canonical pending events | Actual SDK integration test and local CLI. Raw samples/prompts/protected targets excluded. No tracking server, remote export or concurrent multi-exporter guarantee. |
| Application layouts | **36 responsive checks** at 320/390/768/1440; no document or unexpected child overflow; one h1 and no encoding defects | `evidence/responsive.json`; intentional nested row/change strip scrolling allowed. Connected Chrome responsive CSS viewports, not physical devices. |
| Text contrast | **14 checks** across seven project views at 390/1440; zero opaque-text contrast failures after correction | `evidence/contrast.json`; ordinary opaque text only, not full WCAG/screen-reader certification. |
| Keyboard dialogs | Shift+Tab wraps to Cancel, Tab to Close; Escape closes and restores New project focus | `evidence/keyboard.json`. A StrictMode focus issue found and fixed. Native validation blocked missing fixture consent. |
| Browser journey | Preserved v1 → diagnosis → individual update/remove/quarantine/add decisions → held candidate when duplicate removal rejected → changed direction invalidated checks → fresh fixture checks → explicit modal → v2. A second same-account project started empty | Actual Chrome interactions; screenshots in evidence/. No paid provider or semantic research executed. |
| Real download | Chrome downloaded `magnetron-fixture-v2.json`; 7 rows, digest matches, quarantined/removed IDs excluded, parent reference retained | `evidence/download.json`; stored v2 has 8 rows because quarantine is retained. Authored fixtures only. |
| Current console | Fresh workspace and improvement tabs: zero warnings/errors | `evidence/console.json`. During source editing, hot reload exposed duplicate root warnings; entry/component separation fixed it and fresh tabs were rechecked. |
| Landing lock | All **13** selected source/assets retain their recorded SHA-256 | `design/DESIGN_LOCK.json`; landing not edited. |
| Migration | Initial Alembic schema upgrade exercised on disposable SQLite | PostgreSQL RLS migration not executed. Docker engine unavailable; no Neon/account action. |

Commands executed from apps/api: `..\..\.venv\Scripts\python.exe -m pytest tests -q --junitxml=../../docs/evidence/foundation-tests.xml`; `..\..\.venv\Scripts\python.exe -m magnetron.tracking --project <local fixture project>`. From apps/web: `npm.cmd run build`. Locked Python dependencies were synchronized with copy mode after OneDrive rejected hardlinks; no system Python packages were changed. Public npm graph audit reported zero vulnerabilities at install time; that is not a comprehensive dependency/security audit.

## Remaining implementation and risks

- Firebase verified identity mapping, invitations/account roles, privileged service identities and production token rejection cases are not implemented. Live mode fails closed. Fixture identity refuses non-SQLite business stores and cannot authorize production.
- PostgreSQL RLS under restricted NOBYPASSRLS roles, membership bootstrap, transaction-local pool cleanup, concurrent writer races, production migration/restore and composite authority constraints require independent review/testing. SQLite is not a substitute.
- Real uploads/ingestion quarantine, schema/media parsing, rights/privacy review, provider-egress eligibility, R2 adapter and retention/deletion are not implemented. Never put private data into this fixture service.
- Outbox is a canonical local event ledger; Cloud Tasks delivery, worker leases, reconciliation, spend reservations, callbacks, cancellations and independent production release remain later Gate 3/4 work. MLflow single-command replay is tested; concurrent projection leases are not.
- The fixture research path has authored proposals and deterministic checks. Calibrated semantic diagnosis/evaluation, representative sampling claims, fresh qualification, realistic seven-family runtimes and actual learning gains remain unmeasured/unqualified.
- No automatic recurrence, cross-project reuse or method-policy auto-promotion exists. Original retention is a versioning feature, not an erasure policy; already-exported copies cannot be recalled.
- Native app scrolling; reduced-motion CSS disables short transitions. No OS preference toggle, Safari/Firefox, physical mobile device or screen-reader software test in this increment.
- No cloud resource, credential, Firebase setting, external model quota, remote tracking, public deployment or private-data transmission was used.

Next internal gate: continue PostgreSQL/identity and approval/budget/recovery foundation, then fake-provider creation E2E. The new existing-dataset loop reuses that same spine when qualified; it does not replace the primary dataset-creation product.
