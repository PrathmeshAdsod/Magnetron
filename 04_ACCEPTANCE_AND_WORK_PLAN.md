# Staged work and acceptance gates
This is a test/work specification, not a report of executed product tests.

## Gate 0 — Source, scope, and capability discovery
Read the current decisions and repository guidance. Inventory existing code and local runtime. Record browser access, credentials absent, and document conflicts. Produce a decision register and source ledger. Do not ask again for colors, initial scope, or preferred cloud: they are already specified.

## Gate 1 — Visual discovery and choice
Inspect the eight selected public sites; record current observed layouts and unavailable pages. Deliver exactly three runnable monochrome landing concepts with desktop/mobile screenshots and working interactions. Their composition and hierarchy must differ. Validate keyboard/focus, mobile nav, no horizontal overflow, reduced motion, semantics, form behavior, and copy accuracy. No forged social proof or image-only output.

Exit: founder chooses a direction. Without visual access, request the required permission/reference and report the limitation; do not claim visual verification. Documentation and public-source research can continue safely in the active session.

## Gate 2 — Selected design and application flows
Implement selected landing direction with shared tokens and responsive typography. No unnecessary component/service proliferation. Design a small coherent set of app flow screens: projects/empty state, requirement and source intake, internal-research status, sample inspection with scoped feedback, approval summary, production/audit states, dataset/evidence delivery, and organization settings. Show loading/empty/error/permission/pause states. Only expose supported current capabilities. Present the flow together for approval before broad dashboard implementation.

## Gate 3 — Local platform foundation
Local-first environment with PostgreSQL and fake-provider fixtures; no paid calls by default. Typed contracts, migrations, identity mapping, tenant permissions, versioned approvals, policy, artifact abstraction, operation/budget/outbox state. Local verification must not require a live training/simulation service, GPU, Redis, or permanent external orchestrator.

Exit: a representative text project runs from requirement to released fixture artifact with recovery and rejection paths. This integration order does not narrow the seven-family launch scope.

## Gate 4 — Model access and scientific research
Registry with current-source records and reviewed eligibility; curated twenty-candidate target with gaps explicit. Representative direct/aggregated/async adapters. Prompt/skill versioning, evaluator calibration, experiment ledger, protected qualification, feedback intervention, frozen production policy. Add routes only for declared capability needs.

Exit: fixture/integration failure tests pass. Any live smoke test or quality experiment needs explicit model/account/budget/input authorization, and its actual result is recorded. No placeholder “pass” for unavailable credentials or providers.

## Gate 5 — Seven-family qualification and assurance
Each advertised capability has an implementation, fixtures, evaluator/limitations, sample review interface, and current eligibility. Cross-modal compositions test actual alignment. Production auditing, quarantine, accurate counters, retention/deletion, manifest/evidence export, and support/incident procedures work end to end.

A missing capability blocks advertising that capability; do not silently drop the agreed family or mark it completed. Report the concrete gap and scope decision needed.

## Gate 6 — Authorized staging and release review
Price/region/network plan reviewed; paid actions approved. IaC plan inspected before apply. Verify private workers, callback authentication, secrets, restores, quotas/concurrency, log redaction, cost accounting, cold-start behavior, and expected load. Run a controlled staging project and compare receipts with bills where available. Public availability requires explicit approval and an honest support matrix.

## Acceptance families
| Area | Negative test / required behavior |
|---|---|
| Identity | Invalid/expired/wrong-project token rejected; external UID cannot impersonate an internal tenant |
| Tenant isolation | Cross-tenant project IDs, pooled DB context, storage paths, signed URLs, caches, logs, and search remain inaccessible |
| Membership | Invitation acceptance rechecks intended account and authority; an email domain alone cannot auto-join a company |
| Approval | Requirement/recipe/evaluator changes invalidate affected approvals; races do not authorize stale work |
| Spend | Concurrent reservations cannot all spend the same remaining budget; unknown outcomes retain possible exposure |
| Dispatch | Crash around outbox/task creation and duplicate delivery do not double-count or blindly repurchase |
| Async | Duplicate/early/forged/missing callbacks, worker exits, polling backoff, and expiring artifacts handled durably |
| Unknown external outcome | Ambiguous acceptance remains unknown until evidence or an authorized duplicate-risk decision |
| Retry | Queue/SDK/aggregator retries cannot multiply billable attempts outside the declared policy |
| Provider | Unsupported parameters fail before spending; fallback is qualified and recorded under its actual identity |
| Cancellation | Stop admission; handle in-flight/late results without false cancellation/refund claims |
| Evaluation | Judge exception, disagreement, or missing check is never pass; hard constraints cannot be averaged away |
| Experimental integrity | Optimizer cannot read sealed tests through prompts, caches, artifacts, or telemetry; duplicated outputs do not inflate evidence |
| Diversity | Repetitive accepted examples and missing slices trigger dataset-level action |
| Counts | Duplicate/revoked/quarantined samples are reflected accurately; progress can decrease |
| Checkpoints | Hold new admission and bound outstanding work at failed audits |
| Data integrity | Corrupt bytes, missing artifacts, unsafe source files, and incomplete manifests block release |
| SSRF/security | Malicious provider URL/redirect/oversized payload cannot access internal resources |
| Skills/plugins | Prompt injection cannot change spend, permissions, tests, tools, or release decisions; dependencies reviewed |
| Permissions/rights | Missing permitted-use or privacy qualification blocks applicable production use |
| Future decoupling | Full dataset release works with training/compression/simulation services absent |
| Recovery | Restore/migration/replay drills preserve permissions, approvals, and immutable artifact identities |
| Browser UX | Actual rendered viewport/keyboard/state checks; results distinguished from static lint or screenshots alone |
| Honest evidence | Mock results, proposed tests, measured results, and blocked checks are labeled distinctly |

## Reporting format
For each bounded increment provide: scope completed; files touched; commands run and outcomes; sources; screenshots for UI; measured versus mocked behavior; budget/permissions used; blockers; current risks; next gate. Do not mark production ready from unit tests alone. Do not mark scientific quality from attractive demo records alone.

## Change control
Small reversible implementation choices need not interrupt the founder. For scope, architecture vendor, persistent cost, security boundary, external data transfer, or quality-gate changes: state problem, alternative, evidence, trade-offs, migration, acceptance test, and request approval. A bug/security fix within current commitments is not an invitation to leave the system broken pending unnecessary ceremony.
