# Configurable creation/execution foundation — 7 November 2026

This extends the checkpoint/improvement increment. It implements local creation mechanics and tests the domain service on PostgreSQL. Gate 3 has advanced; production identity, delivery infrastructure and real scientific qualification remain incomplete.

## Implemented behavior

- Versioned customer requirements: realistic learner input, target contract, hard constraints, coverage slices, requested quantity, JSON/JSONL export profile. Digests and project revisions prevent stale edits.
- Trusted immutable execution policy: preview/batch caps, maximum local fixture size, lease duration, unit and evaluator version. Alternate batching executes without rewriting workflow logic. Version/fingerprint changes stop old admission.
- Separate research/production authorizations and budgets. Fixture units are explicitly not currency or real provider prices. Bindings include authorizer, unit and ceiling; modifying a ceiling cannot silently broaden its grant.
- Transactional reservation/work/outbox admission; stable work identities, duplicate-safe claims, microbatch continuation and durable receipts. No provider call holds a database transaction.
- Short project-scoped PostgreSQL mutation locks plus optimistic workflow revisions. Concurrent budget admissions cannot spend the same remaining exposure or overwrite cancellation with stale completion.
- Cancellation stops queued work; late output is quarantined and actual fixture cost remains recorded. Unknown outcomes or expired claims retain exposure and block automatic repurchase/release.
- Browser retries retain the command identity for the same intent. A second active workflow for the same requirement is rejected; unresolved possible execution blocks new research admission.
- Final fixture checks independently validate current bindings, batch completeness, artifact hashes, counts, duplicate/schema/group/split checks and metadata coverage before conditional checkpoint-head advancement.
- Local/production profiles, clear fictional company/data labels and offline production preflight. Production rejects fixture seeding, fictional provenance, fixture identity/provider and local persistence; declaring a live adapter name is insufficient.
- Provider/artifact/identity ports. Firebase verifier seam pins project issuer/audience, requests revoked-token checking from an injected SDK callable, requires verified identity and maps exact issuer+subject internally. Actual Firebase network/certificate/token verification is not connected or qualified.
- Frozen schema migrations and targeted membership/history/recovery indexes. Creation metadata history windows are bounded; older records are retained.

## Executed evidence

| Check | Actual outcome | Evidence and limits |
|---|---|---|
| Existing foundation plus new execution suite | 57 passing local tests, two third-party deprecation warnings | evidence/execution-tests.xml. Includes actual local MLflow SDK integration; warnings remain Starlette/httpx and MLflow/SQLAlchemy noload, not suppressed failures. |
| PostgreSQL suite | 5 passing tests on a disposable localhost-only PostgreSQL database | evidence/postgres-tests.xml and postgres-environment.json. Uses non-owner NOSUPERUSER/NOBYPASSRLS effective role, not an owner-only test. |
| PostgreSQL project isolation | Missing context sees no project rows; proper context sees only the explicitly joined project, including denial of a same-account unjoined project | Actual SQL/RLS test. Accounts/identity bootstrap and service-role provisioning are not qualified by this test. |
| PostgreSQL pool context | Transaction-local account context cleared on the next pooled transaction | Actual request-role test. No Neon pooler/network claim. |
| PostgreSQL membership authority | Runtime role cannot insert its own membership into a hidden project | Actual privilege-denial test; membership mutation is deliberately not granted to the request role. Production project/membership provisioning remains separate work. |
| PostgreSQL workflow and budget concurrency | Versioned requirement → preview → independent production grant → bounded batches → fixture checkpoint; four concurrent reservations cannot exceed exposure | Actual service execution under RLS. No throughput benchmark/SLO or billing reconciliation claim. |
| Receipt, cancellation and recovery failures | Duplicate delivery avoids second call; late cancellation output quarantined; corrupt artifacts, changed versions, forged unit/cost, partial payload and unknown outcomes block progression | Executed local tests. Real provider callbacks/reconciliation are not implemented. |
| Adaptability | Configured two-row batches execute as 2/2/2/2/1; default four-row policy executes as 4/4/1 for nine rows | Actual test fixtures; not scientific comparisons. |
| Browser journey | Saved requirement, missing-confirmation validation, explicit research ceiling, queued reservation, preview, direction-only acceptance, separate production ceiling, bounded task processing and independent fixture checkpoint creation | Connected Chrome observations/screenshots. Authored provider ignores custom task wording; no semantic research occurs. |
| New UI states | 20 layout checks across 320/390/768/1440: intake, production authorization, producing, delivered and checkpoint delivery | evidence/creation-responsive.json. No document overflow or sidebar hit-area overlap after repair. |
| New UI contrast and keyboard | Four opaque-text contrast checks; no failures. Native missing-quantity validation blocks save; forward/back Tab follows learner-input/target fields | evidence/creation-contrast.json, creation-keyboard.json. Not a full accessibility audit or physical-device certification. |
| Frontend | TypeScript/static build and pinned Prettier formatting checks passed | apps/web scripts; 18 modules in the executed Vite build. |
| Production guard | The supplied production example is rejected rather than deploying fake company/data | Offline preflight exits 1 as expected; validated profile tests. No production composition is enabled. |
| Download/provenance | Actual Chrome JSONL download contains nine rows; manifest identifies the same nine-row creation fixture, preserved prior checkpoint and unmeasured quality | evidence/creation-download.json. Creation-run provenance is distinguished from an improvement change manifest. |
| Tracking/console | 25 creation metadata events projected to the local MLflow store; final preview has no page warnings/errors | Local CLI output; evidence/creation-console.json. No remote tracking/server or raw row transmission. |

Docker startup initially failed at its Windows inference-manager socket. Old runtime sockets were preserved, and the founder completed the verified official Desktop update/license/admin steps. Docker Engine 29.9.2 then responded. The exact local named-pipe target was verified before creating a disposable pinned-image test container. Only that owned container was removed; no factory reset, broad prune, cloud database or customer data was used. See LOCAL_DOCKER_RECOVERY.md.

The first PostgreSQL migration run caught a reserved `offset` identifier in a check constraint; both model and frozen migration were corrected and rerun successfully. SQLite's prior green result was not presented as PostgreSQL proof.

## Remaining gates and risk boundaries

- Application login remains the server-owned localhost fixture identity. Real Firebase SDK verification, role/invitation lifecycle, restricted provisioning identities and authenticated private worker/Cloud Tasks access remain unrun/unconfigured. The HTTP app continues to refuse a remote database with fixture identity.
- The PostgreSQL tests exercise request-role project rows and the service with explicitly seeded test principals. They do not qualify all identity-table privacy, account bootstrap, membership administration, cloud IAM, Neon settings/backups/restores or tenant-wide attack cases.
- Admission/accounting is in fixture units and scoped per workflow/phase. Real USD estimates/receipts/bills, tenant/project/provider aggregate limits, remote async submission/callbacks, safe artifact fetching and ambiguity reconciliation remain required.
- The outbox is durable intent, not an automatically operating Cloud Tasks dispatcher. Worker triggers and final fixture release controls are clearly outside the proposed customer interface. No permanent polling service or hidden background generation runs.
- Real source ingestion/sanitation/privacy review, R2 storage, large media/sharded export streaming, pagination across full account history, fleet fairness/capacity and live failure/load testing remain incomplete.
- Real prompt/input research, calibrated semantic judges, scoped creation-preview feedback interventions, fresh qualification and all seven-family/composition eligibility are not established. Creation/improvement fixtures demonstrate mechanics only. Training/compression/simulation runtimes remain absent.
- A former fixture checkpoint stays historical and inspectable; later code/policy changes do not rewrite its evidence as a current production qualification. No scientific improvement, downstream learning gain, commercial customer or production reliability is claimed.

No paid provider, cloud provision, remote tracking, public deployment, private-data transfer or credential in repository/chat was used. Temporary company data is visibly fictional; production must use authentic owner-reviewed company/integration data and measured claims at the later release gate.
