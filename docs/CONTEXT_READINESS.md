# Context preparation readiness — 7 November 2026

This record supersedes older increment counts for the current local tree. Recommendation: proceed to further local qualification; hold live provider execution and production deployment.

## Implemented and exercised

| Claim | Actual evidence | Boundary |
|---|---|---|
| Initial context stage for creation and improvement | API rejects research/diagnosis without a current frozen scope; improvements bind checks/release to it; creation approvals bind its digest | Local fixture generator; no scientific generation claim |
| Private documents and reusable evidence | UTF-8 `.txt`/`.md` file chooser tested; immutable source text/chunks and SHA-256; reviewer decisions; jurisdiction/effective period/capture-age eligibility | Up to 20 × 24,000 characters per plan; no PDF/DOCX/OCR, real customer-data qualification or lifecycle deletion worker |
| Bounded RAG mechanics | Exact offsets/digests, need-scoped lexical ranking, source quota, row-wide top-k/character budget; empty/insufficient evidence holds before provider submission | Lexical baseline only, no embeddings/reranking, entailment/contradiction evaluator or measured retrieval quality |
| Safe research mechanics | Separate fixture grant/reservation ledger; public-query-only port; query deduplication, one claim, no DB transaction over provider call, captured notes pending review | Authored search fixtures; no real search, currency spending or original-page scraping |
| Search recovery and revocation | Unknown outcomes/expired leases retain exposure; no automatic retry; queued cancellation refunds only unsubmitted exposure; late canceled output quarantined | No real provider billing reconciliation; live composition rejected |
| Evidence versions remain bound to work | New requirement/snapshot, source revocation/expiry and insufficient context stop further admission/direction/release; delivered rows retain evidence packs | Historical fixture artifacts remain inspectable; no claim that revoked-source content was erased from historic artifacts |
| Project isolation | HTTP sibling-project reads denied; actual restricted-role PostgreSQL tests cover all six context tables and same-account unjoined projects | Hosted Firebase invitation/provisioning, IAM/object URL controls and customer security qualification still pending |
| Native OpenAI adapter shape | Injected Responses-shaped tests validate required live search/domain scope/tool/output bounds, citation spans, source list and malformed receipts | Contract-tested, not live SDK/account integration; a research note is not a verbatim original source; no qualification of a particular model |
| Customer UI | Connected Sources & context page, review/inspect/freeze/retrieve/search fixtures, creation handoff and improvement entry | Existing approved design retained; not a publicly deployed app |
| Tracking | Canonical metadata events; MLflow projection allowlist adds source/snapshot IDs/digests | No query/document/row text exported to MLflow; local SDK projection remains optional |

## Actual verification

- From `apps/api`: `..\..\.venv\Scripts\python.exe -m pytest tests/test_context.py tests/test_execution.py tests/test_foundation.py -q --tb=short --maxfail=2 --junitxml=../../docs/evidence/context-full-tests.xml` — **79 passed** (22 context + 57 foundation/execution tests). Starlette/httpx and third-party MLflow/SQLAlchemy deprecations remain, without failing tests.
- From root: `.\infra\local\verify-postgres.ps1` — **7 passed**, actual disposable PostgreSQL 18.6, effective non-superuser/non-bypass runtime role, migration **0003**, **16 RLS tables**. Includes concurrent research reservations and hidden same-account context rows. Only the exact owned container was removed; no Neon/cloud target.
- From `apps/web`: `npm.cmd run format`, `npm.cmd run build`, `npm.cmd run format:check` — passed. Current build uses the locked existing React/Vite toolchain.
- Connected Chrome: actual Markdown import through supported file chooser, source review, freeze, 994/4,000-character candidate pack, empty-query-match hold, two-call fixture research scope, row-gap search captured pending review, new source excluded from old snapshot, creation handoff/focus, edit/cancel, persistence after API restart/reload.
- **12 responsive checks**: retrieval/intake, expanded source review and plan edit at 1440/1024/390/320px; no document horizontal overflow, zero unlabelled form controls in the measured states. Keyboard Tab from query reached Inspect retrieval with visible outline. **Five sampled text-contrast checks** passed 4.5:1. This is targeted QA, not comprehensive accessibility certification.
- Chrome console capture: no warnings/errors. One full-page capture timed out; documented clip/viewport fallback succeeded. Evidence includes `context-final-desktop.jpg`, `context-mobile.jpg`, `context-gap-mobile.jpg`, `context-responsive.json`, `context-keyboard.json`, `context-contrast.json`, `context-console.json` and `context-interactions.json`.
- All **13** files in `design/DESIGN_LOCK.json` match their locked SHA-256 hashes (`context-landing-lock.json`). Landing 01 unchanged.

Local preview: http://127.0.0.1:5187/?project=681ae2e58e864c958ca477c2a5acd0e2&view=context . The example has one reviewed authored policy document, a frozen snapshot and one additional authored search note pending review. No real law, financial fact or private customer input was used. API 8077 and Vite 5187 remain loopback-only for review.

## Unrun / next gates

No OpenAI API/embedding call, API-key setup, provider experiment, remote tracking, private-data egress, cloud provisioning/migration or public deployment occurred. The adapter is not composed into the live worker. Source discovery is manually specified/reviewed in this increment; automated requirement interpretation, public-safe query planning, source authority/claim verification, conflict resolution, autonomous gap handling and paid-run resumption require further implementation and controlled research.

Before a scoped live pilot: explicit provider/account/model route and current SDK schema verification; price/model+search budget reservations with monetary exposure and reconciliation; query/disclosure policy and data terms; authenticated project access; private storage lifecycle and parser limits; protected split exclusions; actual token accounting; freshness/temporal/domain/citation-support evaluation on fresh groups; and independently enforced release gates. PDF/DOCX parsing needs isolated bounded ingestion and security tests. Larger corpus work should qualify indexed PostgreSQL retrieval before raising local limits.

A current search is not a guarantee of accurate law, governance or finance; reviewed sources can still be wrong. Market research is not a licensed low-latency trading feed. ADR-004 and `research/context-retrieval.md` define the proposal and falsifiable qualification plan. No ranking winner, production SLO, all-seven scientific capability or learning gain is established.
