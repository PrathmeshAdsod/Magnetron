# Local inspection and recovery

## Corrected evidence boundaries (ADR-013)

Ingested binary sources require the exact current parser/image/policy environment. A parser correction can make an earlier source snapshot ineligible even when its bytes and prior review are intact. Preserve that history; ingest and review replacements, quarantine affected prior sources and freeze renewed context. Do not edit old source artifacts/receipts, mark an old result current, or activate recovered workers to bypass the hold.

Source annotations must use passages retrieved for that exact information need. Shared packs retain a need-to-chunk mapping; text can serve more than one need only if selected for each. Historical wrong assignments assess as unknown. Changing the selected claim/passage or the quote/relation/rationale clears browser confirmation. Reload passages after changing source context.

Verifier sums use exact represented values. Use integers for exact minor units; finite floats use their binary representation and need an explicit reviewed tolerance when approximation is intended. Registration/probes send original JSON text; Inspect exact definition shows the server's exact JSON. Do not copy a rounded JavaScript object into a new supposedly identical rule. Draft JSON cannot supply rights_confirmed; use the separate local-rights checkbox.

Unsupported nested DOCX text, symbols/equations or other out-of-envelope material require a reviewed narrowed text copy. No automatic OCR, network fetch or inference is introduced. Actual snapshot `.local/recovery/offline-hardening-20261108` and independent copy `.local/recovery/restored-offline-hardening-20261108` each verified **1,558 artifacts / 8,284,752 bytes**, workers inactive. Current evidence is in OFFLINE_HARDENING_REVIEW.md.

## Documents, retrieval and local criteria (ADR-012)

Keep the API/web loopback-only. Build the trusted local parser from the workspace root with `./infra/local/build-documents.ps1`. This public-package build pins the exact image, pypdf wheel and source/policy identities; its build context contains no customer files. It does not activate an inference/OCR service or recurring worker. Missing/changed parser configuration blocks admission/current parse work. Runtime, image and engine availability are verified by the operator adapter, not the API's configuration-ready flag; unavailable runtime never becomes successful extraction.

In Sources & context, save a grounded information plan, then choose an original and its declared format, scope/effective date, needs and local processing rights. Preserve and queue document saves an immutable original and a durable job. The API never launches the parser. From `apps/api`, run one saved job using the local fixture principal:

```powershell
../../.venv/Scripts/python.exe -m magnetron.document_worker --project PROJECT_ID --job JOB_ID --actor demoowner
```

Refresh ingestion. A successful extraction creates a pending source, not an approved source. Inspect/download the original, inspect normalized text/sections and acknowledge extraction scope before approval. Native page text, OCR/transcription, source eligibility and factual truth remain different claims. For missing PDF text pages, submit JSON naming exactly those page numbers, the original digest and reviewed provenance. Native text pages cannot be replaced. A genuinely blank page may be declared blank with no invented text. The resulting source still needs separate review and freeze.

Canceled/late results cannot apply. Explicit recovery accepts only held environment errors or expired leases, with two attempts. Unsupported files are rejected rather than retried indefinitely; resolve/cancel pending jobs before freezing. A replacement authorized owner receives a new scoped admission and cannot inherit a revoked requester's operation. New reviews/metadata invalidate old snapshots; original corruption or reviewer demotion holds retrieval. Reapproval does not refresh capture age.

Freeze builds a project/need-scoped immutable lexical hybrid index. Query aliases are explicit reviewed plan data, not permission or semantic truth. Inspect retrieval displays exact page/section/offset evidence and a serialized budget. Empty/undercovered packs hold; no automatic search occurs. One shared budget/top-k allocation spans a row's information needs. Actual token accounting and semantic qualification remain live-stage work.

Custom acceptance checks accepts a closed rule definition plus authored positive/error/missing controls. Register draft runs these controls but leaves it inactive. Probe is local; owner activation pins the exact definition/review/engine. New versions retire old active versions; closed versions cannot silently reactivate. Criterion replacement/retirement or reviewer/engine drift invalidates affected creation/improvement approval. A named custom row obligation can bind an applicable active key. Expert/semantic/privacy/physical/cross-modal kinds remain separately held. No rule grants executable tools, network, budgets or release.

Portable creation ZIPs carry visible-record check traces and exact verifier bindings; protected populations/control bodies stay excluded. Workbench exports preserve recorded context/evidence and explicitly identify historical local review purpose. A download is not current production eligibility. Current activation and qualification remain separate from historic records.

Nonfinite JSON (including nested NaN/Infinity) is rejected at registration/probe admission and held by the evaluator itself. A verifier engine change requires fresh exact activation and a renewed workflow; it cannot be repaired by rewriting an old receipt. The final current local demo and browser download are named in `evidence/document-rag/custom-delivery.json`.

The ADR-012 final snapshot `.local/recovery/document-rag-final-20261108` and independent inspection copy `.local/recovery/restored-document-rag-final-20261108` each verified **1,547 immutable artifacts / 8,269,678 bytes**, with workers inactive. Earlier recovery copies remain intact. This is local integrity/recovery evidence only; see `evidence/document-rag/recovery.json`.

## Seven-family local workflows (ADR-011)

Create a separate project for each outcome/family. In Sources & context, review the factual scope and explicit timezone before freezing a snapshot. For the authored offline journey, choose self-contained with an honest rationale; do not use it to bypass factual grounding for real legal/financial/customer work. Create dataset exposes outcome, selected local cases and optional additional evidence requirements. Consent admits fixture research only. Continue runs a finite saved graph; Process one bounded task exposes intermediate generator/evaluator handoffs. Pause stops between tasks; cancel invalidates late output. Recovery requires a held task or expired lease, with finite attempts.

Inspect previews and unknowns. Owner direction acceptance does not authorize a batch; local batch consent and exact release review remain separate. The last stage independently rechecks before creating a checkpoint. Download local review ZIP includes visible JSONL/assets/evidence only. Improve this checkpoint opens the existing semantic improvement workbench. All-four-path audio and missing custom/domain/grounding evidence hold. No browser action in this composition can authorize a real model run or production deployment.

The ADR-011 snapshot `.local/recovery/local-closure-20261108` and independent copy `.local/recovery/restored-local-closure-20261108` each verified **1,296 artifacts / 7,035,544 bytes**, with workers inactive. Recovery distinguishes verified ZIP-internal member names from database artifact references; a stored delivery manifest must match its actual scoped ZIP. Real missing references, tampering and cross-project references remain rejected. The earlier failed inspection copy was preserved and successfully reverified after this scanner correction; no source data was removed or rewritten. See `evidence/local-closure/recovery.json` and `recovery-tests.xml`.

These operations use only local developer state. They do not deploy, grant production access, submit provider calls, migrate a remote database or activate restored workers. Keep recovery copies private: a snapshot contains the original database and document/artifact bytes. The utility does not encrypt or authenticate a whole backup against a malicious replacement.

## Snapshot and restore to a new directory

Run from `apps/api`. Parent directories must already exist. Destinations must be new; the utility refuses overwrite and never deletes source data. Do not copy recovery folders into a public/static deployment bundle.

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.local_snapshot snapshot ../../.local/magnetron.db ../../.local/artifacts ../../.local/recovery/NEW_SNAPSHOT
..\..\.venv\Scripts\python.exe -m magnetron.local_snapshot verify ../../.local/recovery/NEW_SNAPSHOT
..\..\.venv\Scripts\python.exe -m magnetron.local_snapshot restore-copy ../../.local/recovery/NEW_SNAPSHOT ../../.local/recovery/NEW_RESTORE
```

SQLite's backup API captures the database; files are then copied by content identity and checked against database references. Integrity/foreign-key checks, 10,000-file and 256MB total limits, regular-file/path checks and artifact hashes fail closed. This is a bounded developer utility, not arbitrary archive extraction or a sandbox for hostile databases. A failed attempt leaves a private incomplete destination for inspection and does not remove it automatically. A verified copy is still inspection-only. Do not start workers against restored real operations without explicit reconciliation of remote side effects and pending exposure.

On 7 November, the current authored local app was snapshotted to `.local/recovery/current-build-20261107` and restored to `.local/recovery/restored-current-build-20261107`. Both verified 27 artifacts / 521,738 bytes. Automated recovery tests additionally preserved exact workflow/budget state, denied an existing same-account nonmember, rejected corrupt bytes/missing referenced artifacts and refused overwriting an existing destination.

The subsequent semantic-workflow state was snapshotted to `.local/recovery/semantic-build-20261107` and restored to `.local/recovery/restored-semantic-build-20261107`. Both verified 128 artifacts / 1,271,250 bytes, with workers inactive. The earlier snapshot remains intact. This includes local study/receipt/source/media state; it is still not a cloud recovery or scientific qualification result.

## Semantic evaluation jobs

Jobs are canonical study state with a cursor, immutable result references, finite attempt allowance and expiring local CPU lease. Each request evaluates at most two records outside its claim transaction. Reopening the UI can resume queued work; recover only an expired running lease. Cancellation invalidates pending release commands and prevents late results from committing. Source/context/code/runtime/plan changes require renewed review. No scheduler or external paid task is activated by these local controls.

Comparison audit groups are consumed once. A release recheck verifies the same approved frozen population rather than opening another optimization comparison. A subsequent authored-fixture cycle may explicitly append distinct protected controls to a child checkpoint; old records and consumed history remain unchanged. This control is refused for owner-supplied real-data qualification. If a constructor exhausts its distinct-input envelope, widen/review it instead of relabelling old controls as fresh. Exact input nonduplication alone does not establish statistical or semantic independence.

## Unknown delivery or inference

Do not create a new paid logical attempt after a timeout. The delivery/money ledgers preserve unknown state and exposure. A trusted operator can inspect the exact deterministic task identity; NotFound alone does not prove non-execution. Provider receipt reconciliation requires scoped evidence and matching project/request/route/cost identities. MLflow is a projection and cannot refund money, rewrite canonical records or release a checkpoint. No autonomous recovery schedule is active in the local app.

## Withdrawal and retention

Owner-confirmed checkpoint withdrawal appends a notice and denies future export. Historical evidence/bytes stay inspectable; already downloaded copies cannot be recalled. This is deliberately distinct from byte deletion. Production retention, deletion verification, legal holds, backup expiry and customer incident notification need their own reviewed policy and implementation.

## PostgreSQL checks

From the workspace root, `infra/local/verify-postgres.ps1` verifies the exact local Docker named-pipe target and starts one random-named disposable container using a pinned PostgreSQL image, loopback-only port and temporary storage. It migrates that test database and exercises a restricted request role. Cleanup targets only its owned container; it does not prune images/volumes or touch a Neon target. The test password exists only in process environment and is removed by the runner. Use the raw evidence rather than assuming a running Desktop window means an available engine.

## Production containment

The public app composition is still loopback-only with explicit fixture mode. `DeploymentProfile(environment='production')` rejects activation even if adapter labels are changed. R2/Tasks/Firebase/native model SDK ports exist but are not permission to use real accounts. Dedicated identity-management privilege, private-worker IAM, secrets, approved target/vendor/data scope and executed staging/release evidence remain required. No production readiness or public deployment is implied by local recovery.

## Local code and media operator boundary (ADR-010)

The API admits jobs but does not launch candidate code. The separate local-evaluation CLI uses exact pinned images, the named local Docker context, finite per-step attempts/leases and one host capacity lock. No always-on worker or live inference integration is started. Parser/image/policy, source/checkpoint and current-role changes invalidate evidence and affected studies. Use explicit held/expired-lease recovery; cancel invalidates late output. Never prune unrelated Docker resources or activate restored jobs automatically. The full commands, source/license ledger, limits and remaining production gate are in LOCAL_EVALUATION_READINESS.md.

The ADR-010 state was snapshotted to `.local/recovery/local-evaluation-20261107` and independently copied to `.local/recovery/restored-local-evaluation-20261107`. Both verified 176 immutable artifacts / 2,348,040 bytes, including local job/review state, with workers inactive. Prior snapshots remain intact. See `evidence/local-evaluation/recovery.json`.
