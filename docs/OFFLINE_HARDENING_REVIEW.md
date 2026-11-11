# Offline evidence hardening review

8 November 2026. ADR-013 follows the founder's request to finish local gaps and correct discovered flaws. Live inference/search/OCR/embedding calls, spending, private-data egress, cloud mutation and production release remain off. This bounded review does not certify that every scenario or production workload is complete.

## Corrected behavior

| Finding | Correction | Evidence boundary |
|---|---|---|
| Sum verifier rounded large integer totals | Exact accumulation; explicit tolerance for represented floats; finite large integers accepted without float coercion | Arithmetic on supplied values, not accounting/domain correctness |
| Browser JSON reserialization could change reviewed numbers | Original JSON text sent for registration/probes; exact server JSON shown during definition review | Backend validates schema/finite values and retains all existing authority gates |
| Shared context let a claim select another need's passage | Selected chunk IDs bound to each need, enforced at admission and reassessment; shared text still deduplicated | Owner support assertion remains distinct from independent truth/entailment |
| Nested Word content silently disappeared | Unconsumed supported text rejects extraction; inline supported text retained; unsupported symbols/equations held by rejection | Narrow native DOCX envelope, not full layout/Word fidelity |
| Prior binary source could remain eligible after parser correction | Current parser/image/policy environment required; replacement ingestion and owner review required | History preserved; no automatic activation/review or rewriting |
| Assignment edits could retain prior consent | Need/passage/quote/relation/rationale changes reset confirmation; new record/checkpoint resets local form state | Backend still checks the exact current record/need/snapshot |

## Executed evidence

Five new negative regressions failed against the prior code, reproduced in `evidence/offline-hardening/reproduced-before.xml`. The final full local/container regression passed **466 tests, with one existing Windows symlink-privilege skip**, after all backend corrections and the raw-JSON regression. **16 disposable PostgreSQL tests passed**, PG18.6 / migration 0009 / 26 FORCE-RLS tables. The earlier overlapping 66-test affected suite also passed, including six actual document-container cases and parser-drift denial; it predates the final raw-JSON test. Counts are not additive. Source/evidence hashes and raw results are in `evidence/offline-hardening/verification.json`.

TypeScript/Vite and formatting passed. Chrome localhost checks exercised exact large-integer definition registration, correct and one-unit-wrong probes, per-need passage filtering, confirmation reset and two successful owner annotations. Desktop and 320px expanded forms were checked with visible focus; no horizontal page overflow. An actual current native PDF and DOCX were parsed; a separate nested-content DOCX rejected without admitting a source. These are authored fixtures, not customer/benchmark qualification. Screenshots and raw native receipts are in the same evidence directory.

All **13 locked landing files** remain unchanged. Actual local snapshot and independent restore each verified **1,558 artifacts / 8,284,752 bytes**, workers inactive; prior copies remain intact. Existing Starlette/HTTPX and MLflow/SQLAlchemy deprecation warnings remain. No production migration or distributed security/recovery certification is claimed.

Executed from `apps/api`: `$env:MAGNETRON_TEST_SANDBOX='1'`, then `../../.venv/Scripts/python.exe -m pytest tests --ignore=tests/test_postgres.py -q --tb=short --maxfail=1 --junitxml=../../docs/evidence/offline-hardening/local-tests.xml`. The intermediate affected suite used `tests/test_offline_hardening.py tests/test_retrieval.py tests/test_documents.py tests/test_semantic_evidence.py tests/test_verifiers.py tests/test_document_boundaries.py` with `targeted-tests.xml`. Root commands: `./infra/local/build-documents.ps1` and `./infra/local/verify-postgres.ps1`. Three explicit `magnetron.document_worker.step` jobs exercised the actual pinned container. Actual `magnetron.local_snapshot.snapshot` and `restore_copy` functions created independent new destinations. From `apps/web`: `npm.cmd run build` and `npm.cmd run format:check`, after targeted Prettier formatting of changed TS/TSX sources. The final frontend-only copy change clarifies that a normalized source's current review status is shown separately; its final build/format passed.

The current demo is recorded in `.local/hardening-qa.json`; its project URL is `http://127.0.0.1:5187/?project=4119826605ec43e3b6e69421dab5ab8f&view=workbench`. Its amount rule is an inactive authored probe example scoped to L2, not a grant for its unrelated L1 source-review record. No real model experiment or provider call is implied.

## Remaining work

Automatic OCR, external embeddings/reranking/semantic entailment, expert/domain/native-media judgments, wider document formats, large-corpus qualification, real identity/storage/dispatch and production security/load/recovery still need their own implementation, measured evidence and scoped activation. See LIVE_INTEGRATION_APPROVALS.md. Seven-family authored workflows are locally implemented; scientific/generalization/downstream quality remains unqualified. Current gates hold rather than substituting local criteria for missing evidence.
