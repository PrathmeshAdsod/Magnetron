# Current decisions — authoritative reconciliation

## Founder clarification on scenario routing (2026-11-22)

Use reusable model qualification outside customer harness jobs to establish which models and combinations serve particular scenario categories and roles. A project harness starts with that evidence and can use a bounded share of its approved budget to resolve project-specific gaps. The resulting recipe pins exact routes, steps, conditions and costs for review before production. [ADR-015](docs/decisions/0015-scenario-recipes-and-model-qualification.md) proposes the architecture. The existing local selector covers individual calls within this design.

## Primark-inspired appearance (2026-11-14)

The founder directed a blue visual redesign after reviewing the earlier appearance options. The current local landing uses an aqua editorial grid with synthetic-data and evidence examples. The workspace uses the same palette and typography within the approved layouts and workflow. This direction supersedes the earlier monochrome appearance constraint for these surfaces. The original Studio prototype and its design lock remain the record of that earlier approval. See [the redesign record](design/landing/README.md) for sources and local verification.

## Offline evidence hardening (ADR-013, 2026-11-08)

The founder authorized further safe local review and fixes. Exact sum arithmetic and original-text verifier JSON preserve numeric evidence. Shared retrieval now binds selected passages to each precise information need at annotation and reassessment. DOCX cannot silently omit nested supported text, and parser/image/policy changes invalidate affected binary source eligibility until replacement ingestion/review. UI material changes reset source-annotation confirmation. Histories remain intact; no automatic repair/activation or new migration/vendor/live call is introduced. See ADR-013 and OFFLINE_HARDENING_REVIEW.md for measured evidence and the remaining gates.

## Local document/RAG/custom-criteria increment (ADR-012, 2026-11-08)

The founder authorized finishing local ingestion, RAG and custom verifier gaps before live integrations. Preserve binary originals and run supported PDF/DOCX/structured-text parsing only in a separately invoked, pinned, networkless operator container. Keep page/section/offset lineage, explicit unsupported/partial exits and original/review integrity. Scanned-page transcription is original/page-bound and owner-asserted; automatic OCR and model/embedding/semantic calls remain off.

Reviewed snapshots now carry an immutable bounded lexical hybrid index, explicit optional query aliases, exact provenance and shared context-budget allocation. Ranking is not entailment. Custom row/dataset criteria are immutable, calibrated, separately activated project-private declarative rules; source/rule/authority changes invalidate affected approvals. These cannot execute arbitrary code, read sealed references, grant tools/budget/release, or replace mandatory expert/semantic/privacy/physical gates. Migration 0009 adds two RLS tables only in local/disposable acceptance environments. See ADR-012 and DOCUMENT_RAG_VERIFIER_READINESS.md for evidence and limits; no vendor, external-inference-only or production boundary changes.

## Local seven-family creation and coordination increment (ADR-011, 2026-11-08)

The founder requested closure of offline seven-family evaluation/end-to-end gaps and review of internal agent decisions/delegation. A separate semantic creation workflow now pins brief/context/runtime/evaluators, runs authored calibration, uses typed minimum-view role handoffs, separates owner direction/batch/release decisions, checks fresh candidate/qualification/untouched-sealed populations and delivers immutable review checkpoints/bundles into the existing improvement path. Earlier creation workflows remain preserved. Project input history prevents exact recycling across renewals, and unavailable grounded/custom/acoustic/domain/privacy/physical evidence remains held.

Planner/calibrator/generator/evaluator/release-checker roles are compiled local workers in one trusted application. They are not live model swarms, separate production security principals or a new orchestration vendor. Permissions, budgets, finite task/lease limits and release authority stay in code outside instructions. Source-plan timezone is explicit IANA with UTC default. Migration 0008 adds the owner-scoped campaign table; no production migration or new privilege grant is authorized. LOCAL_CLOSURE_READINESS.md, AGENT_COORDINATION.md and LIVE_INTEGRATION_APPROVALS.md distinguish actual local evidence, remaining implementation and scoped future activation. No universal-casebook, production or scientific completion claim is made.

## Original reconciliation and subsequent increments
7 November 2026 • Rev 1 • Implementation brief, not product-performance evidence.

## Precedence and intent
Latest founder instructions govern product choices. This file reconciles prior documents; it does not override environment security or repository rules. The Model Access ADR refines execution. v3 remains useful for scientific and domain contracts but its cloud/orchestration choices are historical. The prototype HTML is disposable design context.

## Locked product boundaries
The initial commercial product is synthetic-data research, generation, evaluation, customer sample review, feedback, approved production, and versioned dataset/evidence delivery. Maintain seven modality/task harness families. Customers describe outcomes; internal research and agent coordination belong to Magnetron. Customer applications and their agents/retries remain customer-owned.

Training and capability compression belong in company planning from inception, but their runtime and customer-facing release are deferred. Simulation and online Decision API are also not initial offerings. Future interfaces cannot become dependencies of a data delivery. Data qualification does not prove downstream model improvement.

A mature-company ambition defines rigor and polish, not fictitious customers, history, revenue, results, certificates, or operating scale. No guarantee of perfection or valuation is authorized.

## Supersession register
| Earlier statement | Current decision |
|---|---|
| All commercial pillars live at launch | Data/evaluations first; future training/compression/simulation contracts now, runtimes later |
| AWS ECS/Fargate, RDS, S3 | GCP Cloud Run/Tasks/Jobs, Neon PostgreSQL, Cloudflare R2 |
| Temporal-first orchestration | Application-owned PostgreSQL state, outbox, Cloud Tasks, reconciliation |
| Clerk identity | Firebase Auth: Google plus email/password; internal authorization |
| Model access as server or extra harness | Shared platform subsystem in private execution workers; external inference only |
| Every listed provider must be integrated/funded | Qualified routes added for concrete capability/cost/privacy needs |
| All twenty models called on every project | Curated candidate pool, subset chosen by eligibility, task evidence, and research budget |
| Exact global top-20 ranking assumed | Current identities and evidence must be researched; no fabricated ranking or parameter counts |
| Existing HTML is final or faithful reference | It is nonbinding; produce three new browser-researched options and get selection |
| Blue/white palette A, maroon, orange variants | Superseded: monochrome light theme, black CTAs, near-black text, neutral surfaces |
| Customers choose prompt searches/harness swarms | Customers choose outcomes and approve directions; internal machinery is hidden by default |
| Skill text authorizes tools | Executable policy and external authorization own tool permissions |

## Selected HLD and ownership
| Concern | Starting selection | Rationale / limit |
|---|---|---|
| Public assets | Cloudflare Workers Static Assets | Static distribution without always-on web compute; verify free tier/limits |
| Frontend | React/TypeScript, Vite app; static/prerendered marketing | Browser-native responsive product; no unnecessary SSR dependency |
| API/execution | FastAPI/Pydantic OCI containers on Cloud Run | On-demand private workers; zero minimum instances; cold starts accepted initially |
| Business state | Neon PostgreSQL, SQLAlchemy/Alembic | Portable relational authority; verify suspend/connection/backup limits |
| Artifacts | Private R2, S3-compatible adapter | Portable artifact references; GCP-to-R2 egress still requires measurement |
| Dispatch | Cloud Tasks and application-owned outbox | Durable deliveries; duplicate-safe consumers required |
| Long bounded work | Cloud Run Jobs | Not a way to keep a process alive while waiting for a remote async API |
| Auth | Firebase identity + internal user/org/project tables | Managed login, no Firebase business-data dependency |
| Research runtime | Magnetron-owned bounded controller and specialized workers | Experiments justify complexity; no unlimited debating swarm |
| Model access | Registry/policy/routing/accounting/lifecycle/adapters shared package | No model server, no separately deployed general inference proxy |
| Evaluations | First-class validators; optional MLflow adapter | Tracking is not permission or release authority |
| Operations | Managed secrets, scoped IAM, redacted telemetry, IaC | No credentials in browser/prompts/repository; no always-on monitoring dependency |

Deploy nothing paid by default. No GPUs, weights hosting, Kubernetes, permanent workflow polling, Redis cluster, graph database, or Kafka on launch dependency path. Region, concrete quotas, spending caps, custom domain, and credentials remain deployment inputs to confirm—not reasons to invent values.

## Source-of-truth rules
PostgreSQL: tenants, permissions, contracts, approvals, versions, operations, budget exposure, releases.
Object storage: artifact bytes and immutable manifests; access eligibility can later be revoked.
Cloud Tasks: delivery mechanism, not sole business state.
Provider receipt: observed remote execution evidence, not proof of dataset quality.
MLflow/telemetry: projections/diagnostics, not independent editable copies of authority.

Store internal IDs for users and organizations. Map external issuer + subject to internal principals. Each pooled DB transaction must establish/clear the right tenant context under tested access rules. Browser project IDs and Firebase identity alone are never sufficient authorization. APIs and workers recheck relevant policy versions and cancellation.

## Execution invariants
Create operation/reservation/outbox transactionally; never hold a DB transaction across a provider request. Distinguish logical sample and paid attempts. Reconcile possible external acceptance after timeouts; do not claim exactly-once billing. One engine owns retry policy across SDK/queue/aggregator layers.

Submit remote async job, persist ID, exit, authenticate/deduplicate callback or poll with backoff, capture artifacts promptly. Late/canceled/unknown results remain inspectable and cannot be blindly accepted. Recovery scans require a declared schedule and cost; an outbox is not self-dispatching.

Generators/evaluators cannot alter acceptance thresholds or release authority. Skills cannot override these safeguards. Evidence, cached results, private research, and protected tests remain permission-scoped. Cross-modal alignment must be tested, not inferred from successful component calls.

## Business/engineering approval boundaries
No credentials or account intervention is needed to create public-reference design options and local fake-provider tests. Ask before login-only reference access; user enters credentials in the UI.

Ask before spending, consuming provider quota with private data, opening/altering cloud resources, public deployment, billing/auth/DNS changes, destructive migrations, or moving customer data. An approval must specify account/environment/scope/budget as applicable; do not invent a default monetary authorization.

Architectural improvements inside existing boundaries may be implemented with tests. Scope/vendor/privacy/budget/release-boundary changes need a short proposal and approval. Prices and model rankings are empirical/configurable facts, not frozen architecture.

## Design decisions
Primary reference: Dub at https://dub.co/ (not dub.com). Secondary app reference: https://attio.com/. Supporting: Resend, Cal.com, Stripe, Framer, Supabase, Clay.

Light theme only initially; neutral white/near-white canvas, near-black text/buttons, subtle borders, excellent modern sans-serif typography, generous hierarchy/whitespace. No branding blue. No decorative images, invented symbols, gradients, rainbow cards, fake social proof, exaggerated numbers, or filmmaking everywhere. Meaningful illustrative product UI is allowed; clearly label its examples.

Prototype selection is required before production UI. Provide three responsive HTML/CSS/JS alternatives with materially different composition and storytelling. Do not merely recolor the old page. Capture actual rendered desktop/mobile results and fix defects. Follow with coherent app-flow design review, not many disconnected dashboard mockups.

## Still unverified
No exact twenty-model roster, provider permissions, live comparative results, optimal prompt program, scientific superiority, production SLO, customer demand, or unit economics is established by this handoff. Codex must not turn aspirations or sample fixtures into facts.

## Founder update — 7 November 2026, application implementation

The founder locked refined landing 01 and approved the full customer-flow review, authorizing local implementation. Add improving existing datasets alongside the primary creation-from-scratch workflow. Start from a preserved current checkpoint; diagnose dataset-level needs, propose explicit row/dataset interventions, review and qualify before versioned release. Sampling such as 500 of 10,000 is a diagnosis proposal, not whole-population certification. Add/update/remove/quarantine must preserve lineage and cannot silently overwrite the original or inherit stale approval.

One account may have multiple explicitly isolated projects. No cross-project source, retrieval, feedback, dataset or private research reuse is enabled now; future sharing needs its own explicit access/purpose/lineage design. Continuous dataset improvement and internal method improvement are separate controlled loops, initially manual rather than automatically recurring paid work.

MLflow remains the optional internal tracking adapter already specified; the local implementation now exercises metadata-only SDK projections from canonical events. It does not become approval or dataset authority, a public customer tool, or an always-on server dependency. GCP/Neon/R2/Firebase/Tasks and the API-only/shared-model-access architecture remain unchanged. See docs/decisions/0002-project-checkpoint-improvement.md and docs/READINESS.md for decisions, actual implementation evidence and outstanding gates.

## Founder update — configurable implementation and temporary data

Continue implementation with scalability, adaptability and customization. Fictional company data and fake providers are permitted temporarily for clearly labeled development/testing. Production must use original owner-reviewed company/integration information and genuine qualified capabilities/evidence. Implemented profiles reject fixture/provenance shortcuts in production; no silent promotion of demonstration data or claims is allowed. This authorization does not grant cloud deployment, spending, credential sharing or private-data transmission. ADR-003 and EXECUTION_READINESS.md record the current bounded implementation and evidence.

## Founder update — initial context, documents and current research

Prepare task-specific context before samples/research: interpret the information needed, ingest permitted customer documents, use OpenAI web search for approved public research, preserve source provenance and retrieve only bounded relevant chunks. Missing row evidence calls for bounded additional research, storage and review. Keep each account project isolated. Currentness, factual accuracy and source eligibility require distinct checks; RAG/search are not accuracy guarantees. ADR-004 specifies the implemented local gate and proposed qualification work. Live calls, monetary grants and private-data transmission remain approval-gated.

## Founder update — advanced-workflow research before further coding

The founder recognizes the current foundation stage and requests deliberate research/design before further product implementation: multiple advanced/complex examples for every harness, proprietary custom data/evaluation processes where needed, strong standard-product trust, evaluation-first workflows, blind spots and weakness analysis. Current work is a reviewable research package at docs/research/advanced-workflows-2026-11-07/README.md, with ADR-005 explicitly proposed rather than implemented. No new application code, live experiment, qualified capability, vendor/data boundary or production approval follows from the package. Review its conclusions and bounded code-entry gates before the next product coding increment.

## Founder update — stepwise implementation authorized

The founder accepted the research and requested implementation step by step. Implement bounded local increments under the proposed shared-platform/specialized-harness architecture; this supersedes the preceding research-only pause. The first increment adds scientific contracts, a truthful seven-family catalog, fail-closed evaluation and a backward-compatible language fixture bridge, documented in ADR-006 and SCIENCE_CONTRACT_READINESS.md. Scientific qualification remains pending for all seven families. Further local engineering does not need repeated approval; spending, private-data transmission, cloud changes, deployment and other existing scoped-approval boundaries remain in force.

## Implementation update — controlled runtime packages

ADR-007 adds the data-only runtime loader, six pinned authored instruction packages, externally scoped fixture reviews/policy, two language fixture recipes and one compiled fixture extension. Selection loads only applicable phase instructions and declared reference sections. Version/review/policy drift stops or quarantines affected work; independent fixture release rechecks captured packs/audits. Project-private package namespaces remain isolated. Instruction text cannot grant tools, spend or release. Scientific benefit, real research/diagnosis engines, other family runtimes and production qualification remain pending. RUNTIME_READINESS.md records actual local tests and filesystem/Docker limits; no new external action is authorized.

## Implementation update — platform adapters and observable research

ADR-008 adds tested local identity/invitation, private artifact/dispatch/OIDC, integer-currency and finite-attempt boundaries, text/HTML original preservation, strict native shared model-access transport and a disabled twenty-candidate discovery snapshot. These are explicit SDK/HTTP seams, not activated cloud services or qualified provider/data routes. LiteLLM and direct/async modality integrations remain unqualified/pending. Keep budget/identity/release authority outside skills and SDK convenience behavior.

Seven distinct authored procedural controls now produce actual text/structured/PNG/MP4/WAV observations with narrow checks, project-private research history and explicit unknowns. They are development controls, not the advanced casebook acceptance cases or commercial support. Reported observations remain reported; scoped feedback proposes changes without applying a production policy. Source originals remain project-private; normalized offsets, semantic limits and no implicit private web queries are explicit. Withdrawal blocks future export while preserving history. Local recovery never activates workers.

Docker is recovered and current migration 0005/21-table RLS tests ran on disposable PostgreSQL. PLATFORM_RESEARCH_READINESS.md records executed evidence and outstanding Gates 4–6. Multiple same-account projects remain isolated. No public deployment, real inference/search, private-data egress, production migration or new scientific qualification is authorized or claimed.

## Implementation update — local semantic and advanced workflows

The founder requested local work first, especially semantic dataset improvement and all seven advanced harness workflows. ADR-009 implements typed task/evidence records, four explicitly bounded casebook-linked paths per family, actual observation checks, source-bound row retrieval/owner annotations, selective repair/quarantine, coverage and duplicate checks, reviewed interventions and preserved child checkpoints. The existing creation-from-scratch spine and mechanical fixture remain intact. These partial local task contracts do not establish the full advanced casebook, a generic NLP judge, speech correctness, arbitrary-code execution safety or real natural-media/domain qualification.

Heavy checks use persisted two-record CPU jobs with revisions, bounded leases/attempts, cancellation/recovery and separate independent release rechecks. Protected dependence groups never enter diagnosis; comparison groups are consumed once. Continued authored cycles can explicitly append distinct protected controls while preserving old records and consumed history. Real-data qualification cannot use this authored substitute. Applicable data-only runtime instructions are pinned; permissions, budgets and release remain code authority.

Migration 0006 adds the project-correlated semantic-study table (22 RLS tables total), tested only on disposable local PostgreSQL. The connected Advanced workflows/Improvement UI exposes record evidence, precise decisions, audit/hold states and purpose-scoped delivery. SEMANTIC_WORKFLOW_READINESS.md records actual local/browser/PG evidence and remaining gates. Owner source annotations remain assertions, not factual certification. No live integration, provider call, spend, private-data transmission, production migration or cloud deployment occurred.

## Local evaluation increment (ADR-010, 2026-11-07)

A separate local operator worker now executes bounded Python/JavaScript behavioral contracts and native media inspection. It is not an inference server or an approved production hostile-code sandbox. Jobs/receipts are project-, checkpoint-, source-, evaluator- and environment-bound; execution limits and attempts live in code outside skills. Actual recorded speech, a photograph and natural video carry public source/license provenance. Reference and speaker-time metrics plus typed reviewer observations remain distinct from acoustic/vision/content qualification, which stays held. The HLD, external-inference-only policy, all-seven scope, project isolation, landing lock and live approval gates are unchanged.
