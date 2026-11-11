# Runtime instruction and recipe increment — 7 November 2026

Status: local implementation and fixture integration; no scientific skill benefit or production capability qualification.

## Implemented behavior

| Component | Actual behavior |
|---|---|
| Package contracts | Strict manifests, content/section digests, provenance, typed planning interfaces, applicability and authored-unqualified evidence status. |
| Trusted review registry | Exact package ID/version/digest, external fixture-review/revocation state, project scoping and review revision. Package text cannot create its review. |
| Six seed packages | Requirement interpretation, context evidence, prompt-program research, evaluation/feedback calibration, production assurance and dataset improvement. Original templates remain untouched. |
| Recipes/extensions | Two phase-specific language fixture recipes (create/improve modes), one existing compiled fixture provider; no dynamic import, customer code or executable skill loader. |
| Loader | Bounded regular UTF-8 Markdown reads; safe project-scoped paths; symlink/junction rejection; exact manifest/file/section verification; selected references only; known schema refs; immutable content with exact line endings. |
| External policy | Extension allowlist, permitted purpose and instruction/reference/aggregate byte and count limits. Monetary grants/reservations and release remain in their existing canonical service. |
| Scope | Shared authored seeds and project-private namespaces; same name/version can exist separately across projects. Owner-only catalog access. No private package import/registration endpoint. |
| Execution integration | Requirements pin recipes/reviews/policy, pending work stops on drift, in-flight revocation quarantines captured output, and independent fixture release rechecks the actual pack and audit. |
| Lineage | Batch artifacts retain exact instruction packs; metadata-only audits record recipe/extension/review identities and selected reference sections. Typed records pin the runtime recipe. |

The planning output interface is a project/purpose-scoped proposal with evidence references and `proposal_only` authority. Its existence is not an implemented model planner. Skills request no tools; their text is data and cannot alter existing grants, budgets, sealed-test access or release decisions.

Default create research loads prompt-program research + context guidance and one selected worksheet. Production loads assurance + context guidance and one worksheet. Improve-mode fixture research selects dataset-improvement + context guidance. The other registered seeds are available only within their explicit fixture-review applicability. A fixed fixture generator receives the pack but does not interpret those instructions or establish a causal quality benefit.

## API and compatibility

- `GET /api/projects/{pid}/runtime`: owner-only scoped review/recipe metadata and the current requirement binding. No raw private skill content or arbitrary load/registration command.
- `GET /api/science/schemas`: adds runtime skill, recipe and planning-proposal schemas.
- Existing requirement payloads and batch/checkpoint artifacts add versioned runtime evidence. Checkpoint manifests expose audit metadata, not raw instruction bodies.
- Existing row exports, project isolation, context snapshot gates and fixture-only execution remain.
- Historical specs/artifacts remain inspectable. A historical requirement without the current runtime/scientific bindings cannot admit new work; save/review a new version. No migration or silent history rewrite.

The separate existing-checkpoint diagnosis/mutation path is still the earlier authored mechanical fixture. Loading the improve-mode recipe in creation execution is not a new semantic diagnosis capability. Canonical experiment/feedback/diagnosis integration remains future work.

## Actual verification

From `apps/api`:

```powershell
..\..\.venv\Scripts\python.exe -m pytest tests/test_runtime.py tests/test_science.py tests/test_execution.py tests/test_context.py tests/test_foundation.py -q --tb=short --maxfail=2 --junitxml=../../docs/evidence/runtime-loader-tests.xml
```

**212 passed, one skipped**: 72 new runtime cases passed, one additional runtime test skipped, and the prior 140 local tests passed. [JUnit results](evidence/runtime-loader-tests.xml) and [verification manifest](evidence/runtime-loader-verification.json). Separate consistency checks also verified all six package manifests/eight declared sections and preservation of original template bytes. The skip is creation of an actual filesystem symlink: this Windows process lacks the required privilege. Separate simulated symlink/junction rejection paths passed; they do not replace a real filesystem or container sandbox qualification. Two existing Starlette/httpx and MLflow/SQLAlchemy deprecation warnings remain.

Tests include package/section byte fidelity; tampered files/manifests; traversal, URL and executable paths; BOM/binary/NUL/oversize inputs; undeclared/duplicate sections and JSON keys; schema mismatch; external limits; no execution/permission expansion from malicious instruction text; protected purpose exclusions; project-private same-name packages and absence of cross-project reuse; review/policy drift/revocation; unsubmitted exposure refund; in-flight quarantine/cost settlement; requirement rollback/history; scoped API access; complete fixture delivery and independently rejected tampered pack/audit evidence.

All thirteen locked landing hashes matched. No UI source changed; no new rendered browser/accessibility claim. No SQL schema or RLS change. The local Docker `desktop-linux` Linux engine named pipe remains unavailable, so PostgreSQL/container tests were not rerun; the earlier seven PostgreSQL results are historical. No cloud fallback, Docker repair, paid call, private data transmission or external deployment occurred.

## Review and release boundaries

- `reviewed_fixture` means this internal instruction-only package is admitted for authored development fixtures. It is not legal clearance, independent security certification, scientific calibration or production qualification.
- Source/manifest/section digests detect identity changes under the trusted build assumption. They do not authenticate a compromised host or prove factual content.
- The runtime package directory must become deployment-owned/read-only. Reproducible OCI packaging, resource isolation and actual filesystem behavior remain staging work.
- Current caps count instruction/reference UTF-8 content. Real routes need their own full-request tokenizer/media/context and output-headroom accounting.
- No claim that prompt injection is solved for future models; tests establish this loader's lack of script/tool/spend authority. Actual skill benefits, model behavior and adversarial performance require controlled experiments.
- No new scientifically qualified family, custom client solution, actual research winner or learning gain.

Next: local identity/membership and execution adapter boundaries, private artifacts/dispatch/recovery and real-cost accounting; then scenario-first research/evaluation ledgers and separately approved provider experiments. The seven-family qualification plan and current HLD remain unchanged.
