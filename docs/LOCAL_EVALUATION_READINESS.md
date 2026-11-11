# Local code, speech and natural-media evidence

This extends the seven-family foundation; it is not scientific qualification or production activation. The locked landing and approved app foundation are preserved. See ADR 0010 for rationale and boundaries. Current executed totals and source hashes are recorded in `evidence/local-evaluation/verification.json` after final verification; older semantic-build totals are historical.

| Capability | Implemented local behavior | Remaining boundary |
|---|---|---|
| Isolated code | Durable jobs; actual multi-file Python and JavaScript in constrained containers; host-side ledger/pagination oracles; immutable receipts | Small authored cases; no arbitrary patch/SDK/GUI qualification, TypeScript compilation, distributed sandbox or hostile tenant security certification |
| Speech files | Actual licensed recorded speech; bounded isolated decode; original and mono preview lineage; peak/RMS/clipping | No ASR/TTS/translation or local model inference; channel downmix can change evidence |
| Speech references | NFC/casefold word alignment, WER, bounded CER, critical lexical anchors; exact small speaker-time label permutation with overlap, zero collar | Annotation agreement only; word metrics do not certify acoustic truth, speaker identity, semantic equivalence or prosody |
| Natural stills | Actual licensed photograph; PNG/JPEG/WebP; EXIF orientation; metadata-clean preview; source-coordinate region validation | No calibrated vision/OCR/editor judge; original must be reviewed |
| Natural video | Actual licensed natural-scene clip; bounded full video decode; source timebase; playable normalized preview retaining optional audio | No calibrated temporal, identity, caption or AV judge; no absence claim from sparse frames |
| Media observations | Full-original acknowledgment; task-specific typed criteria, source windows/regions, current-role checks, immutable reviewer history; disagreement holds | Reviewer submissions in tests are authored fixtures, not actual expert/listener qualifications; two votes cannot remove content hold |
| Dataset improvement | Required local receipts integrated into record diagnosis/audits; source/target/checkpoint/environment/review changes invalidate bindings | Protected records cannot be queued as a debugging oracle; fresh scientific evaluation population still required |
| Persistence/security | New job table, revision/leases/cancel/recovery/idempotent admission; project/checkpoint RLS; local one-container host lock | Local SQLite/Docker composition only; no production grants, distributed capacity, escape certification or cloud integration |

## Local use

Keep API and web loopback-only. In a new Agents, Audio, Images or Video project, review a self-contained source plan for the authored mechanics test, then open Advanced workflows, consent to local processing and select **Load code / recorded-media examples**. Existing datasets are not overwritten. These small examples intentionally have no scientific qualification cohort. Public media has source/license attribution; a published transcript stays evaluator-only.

Queue a visible development/preview record. The API only saves the job. From the workspace root, prepare the trusted local parser image with:

```powershell
./infra/local/build-evaluator.ps1
```

This build downloads official Debian packages when absent; the resulting exact image is pinned. It does not contact inference providers. The adapter deliberately refuses a remote Docker context, absent image, changed parser/policy or missing built-in seccomp. Rebuilding an image can change evidence bindings; restart the API and re-evaluate affected records after an operator environment change.

From `apps/api`, run one saved job:

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.local_eval_worker --project PROJECT_ID --job JOB_ID --actor demoowner --drain
```

`demoowner` is the local fixture principal only. Verified identity remains a separate staging gate; no browser field can change this principal. The worker refuses non-SQLite composition, checks the current owner, holds one local capacity lock, executes one case per committed step and exits after at most four steps. No permanent polling loop or worker is launched by the UI. Refresh results to inspect the saved evidence. Explicit recovery is available only after an expired lease or held environment error, with at most two attempts per step. Candidate failure does not authorize unlimited retry. Cancellation invalidates the lease; a still-running bounded step may finish, but its result cannot apply. Crash recovery reconciles only the deterministic container bearing the exact job label; never prune unrelated containers.

For media, play the preview, inspect the original and provide an observation for every criterion with valid source intervals or regions. Another existing authorized reviewer can open the linked review page using their own identity. Local fixture UI does not simulate a second human identity. Consensus is not scientific qualification. Conflicting speakers, negation, numbers, identity changes, unsupported captions, insufficient visibility or incomplete windows require uncertainty/hold, additional observations and later calibrated adjudication—not an average score.

## Primary sources inspected 2026-11-07

- [Docker run](https://docs.docker.com/reference/cli/docker/container/run/), [resource limits](https://docs.docker.com/engine/containers/resource_constraints/), [engine security](https://docs.docker.com/engine/security/): confinement flags and daemon/kernel boundary. Documentation is not a container-escape audit.
- [FFmpeg protocols](https://ffmpeg.org/ffmpeg-protocols.html), [FFmpeg options](https://ffmpeg.org/ffmpeg.html): format/protocol allowlists, explicit stream selection, allocation/transform options. The local built image's actual package versions are recorded; latest web docs do not establish installed security status.
- [Pillow ImageOps](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html): orientation normalization. Actual container version is recorded independently of host/web-documentation version.
- [NIST SCTK](https://github.com/usnistgov/SCTK): reference-alignment/scoring context. This code has its own declared normalization and deterministic tests; it is not a claim of SCTK parity or speaker benchmark certification.
- [OpenSLR LibriSpeech](https://www.openslr.org/12/): recorded English read-speech corpus, CC BY 4.0. Only one bounded clip and its published transcript were extracted, without extracting archive paths or downloading the full corpus.
- [Wikimedia photograph](https://commons.wikimedia.org/wiki/File:JPEG_example_flower.jpg): David Crawshaw image/composition, CC BY-SA 3.0; local transformed previews retain this license/attribution.
- [Wikimedia natural video](https://commons.wikimedia.org/wiki/File:V8.webm): BMKME, rainbow over Murchison Falls, CC0; 240p Commons derivative used. Published descriptions are provenance, not our own qualified scene labels.

Per-asset checksums, exact URLs, attribution, license links and transformations are in `fixtures/local-evaluation/*.provenance.json`. License pages are source assertions; no company-wide legal assurance is implied. Media fixtures are for local pipeline verification, not synthetic customer data, benchmarking independence or model training gains.

## Review findings addressed before closure

Final review tightened receipt validity to require the requester to remain a current owner, preserved environment-error artifacts separately from successful case receipts during bounded recovery, and corrected image-region JSON-array admission while retaining strict coordinate types/bounds. Actual HTTP tests cover image/video observation submission, missing criteria and out-of-source regions/windows; repeated submissions and role revocation never create independent reviewer authority. An authored uncertain observation exercised the browser save flow; it is explicitly labeled a UI fixture and is not listener/expert evidence.

The local decoder image actually contains Python 3.11.2, Pillow 9.4.0 and Debian FFmpeg 5.1.9-0+deb12u1, independently recorded in decoder-environment.json. These differ from host package versions and current documentation. No installed-image security qualification, local inference or latest-version claim is made.

## Executed final checks

- Full local suite with explicit container-test opt-in: **346 passed, one existing Windows symlink-privilege skip**, no failures/errors. New coverage includes actual code/media containers, confinement/resource limits, dishonest self-grading, malformed media, bounded recovery, canceled/late output, head changes, role revocation, protected access and actual JSON HTTP region/time submissions. Existing Starlette/HTTPX and MLflow/SQLAlchemy deprecation warnings remain.
- Disposable PostgreSQL: **13 passed**, PostgreSQL 18.6, restricted nonowner/non-bypass role, migration **0007**, **23 FORCE-RLS project tables**. Same-record concurrent admission is idempotent; cross-project checkpoint/job and viewer access are denied. No Neon target or production grants.
- Frontend TypeScript/Vite build and Prettier check passed. All **13 locked landing file hashes** match.
- Actual connected Chrome: desktop 1536×686, mobile 390×844 and 320×740; no horizontal overflow, Geist rendering, keyboard focus, decoded audio/image/video readiness, audio and video playback completion, job queue/refresh, current code receipts, review navigation, disabled acknowledgment state, authored uncertain-observation save, and out-of-bounds image-region rejection followed by correction/save. Direct extension-origin raw-API navigation was rejected by the cross-site guard; the normal app source link worked. The guard was preserved. No login/account/unrelated tabs were accessed. The earliest incorrectly labeled 390 capture was replaced after verifying actual viewport dimensions. Final screenshots are in evidence/local-evaluation/.
- Final standalone operator CLI completed **eight current-bound demo jobs**: three narrow code programs (eleven behavioral cases) and five media inspections. All three code programs matched their specific authored oracles; five inspections passed integrity. These counts are operational fixture evidence, not sample-quality or generalization scores. Speech substitutions and mandatory content holds remain visible.
- Actual snapshot and independent restore copy verified **176 immutable artifacts / 2,348,040 bytes**, including durable evaluation/review state, without activating workers. No owned evaluation container remained. Recovery is local inspection-only; no cloud restore is certified.

| Release dimension | Actual evidence / status | Owner role / remaining gate |
|---|---|---|
| Engineering and isolation | Locally tested, bounded profile and negative cases | Platform maintainer; production hostile-code isolation/image/capacity review held |
| Scientific quality | Narrow behavioral/reference checks only; media content unknown | Evaluation lead to assign; calibrated judges/listeners, fresh representative qualification held |
| UX/accessibility | Rendered desktop/mobile and focus/flow checks | Product owner; broader accessibility and real-identity acceptance still required |
| Cost/capacity | Zero provider calls; finite local attempts and one worker slot | Platform owner; cloud cost/capacity evidence requires scoped staging authorization |
| Operations | Durable jobs, exact cleanup, actual local backup/restore | Operator; hosted recovery, retention/deletion and incident drills held |
| Customer/business | Authored tasks and licensed public observations | Founder; authentic customer acceptance and utility unmeasured |

Local implementation is reviewable. Live/scientific and production release gates remain held; this work does not certify a production-ready company.
