# ADR-007 — Controlled runtime packages and recipes

7 November 2026. Status: implemented and locally tested with authored fixtures; scientific benefit and production use unqualified.

## Problem and authority

The founder authorized continued stepwise implementation after the scientific-contract increment. The supplied runtime skill templates were authored seeds, with no application loader, reviewed package identities or controlled recipe selection. Reading those directories automatically would conflate instruction text, applicability and executable authority.

Implement a data-only loader and a trusted, version-pinned registry within the existing worker codebase. There is no new service, vendor, spend, external data path or deployment. The existing GCP/API-only HLD and separate authorization gates remain unchanged.

## Decision

Six immutable version-directory snapshots are registered by exact manifest SHA-256 in `runtime_catalog.py`. Each manifest pins its instruction file, declared reference files/line sections, applicable families/phases/purposes, provenance and known planning-interface schemas. Package metadata has no tool, permission, budget, executable module, script or qualification field.

Separate `SkillReview` registrations own fixture-review status, revocation, scope and applicability. `RuntimePolicy` owns executable-extension allowlists and byte/count limits. Existing PostgreSQL-backed operation/budget/grant logic remains monetary and release authority; loader policy cannot spend or replace it. Shared registrations contain repository-authored seeds only. Project-private registrations use project-qualified keys and filesystem namespaces, including when two clients use identical skill names/versions. No upload or registration API is exposed.

Two language fixture recipes select phase-specific guidance for create/improve project modes. The only executable extension is the existing compiled fixture provider. A descriptor identifies this fixed handler; it cannot import a user-supplied module. Other families may use authored guidance as data under their review scope, but have no executable recipe here. Family qualification remains unchanged.

## Loading, versioning and evidence

Only a trusted recipe selects packages/reference IDs. Verify exact review, schema and file identities, reject links/unsafe paths/non-regular or oversized files, decode strict UTF-8, preserve instruction/section bytes, and load selected line intervals only. Markdown links/frontmatter are not executable or followed. Duplicate JSON keys, unknown fields/schemas and changed bytes fail closed. Instruction/reference byte limits are controls for this loader, not model-specific token or whole-request guarantees.

New requirements include the exact recipe, selected skill/review identities and platform policy digest in the immutable spec. Source-level scientific implementation binding now covers the loader/catalog/contracts. Admission verifies all pinned recipe stages; execution supplies only its phase's frozen pack. Batch artifacts capture exact packs plus metadata-only audits. After a call, current authority is rechecked. Changed/revoked content holds pending work or quarantines in-flight output; the actual observed fixture cost is retained. Independent fixture release reconstructs and compares packs/audits and typed scientific evidence. Typed records reference the actual runtime recipe.

The fixture receives the pack but generates its fixed authored template. Loading instructions is not evidence of executing their scientific methods or improving quality. Task correctness and source support remain unknown; fixture checkpoint creation is explicitly mechanical, not scientific release.

## Compatibility and limits

No database schema/RLS migration, frontend change, dependency installation or inference call. Legacy JSON/JSONL exports and historical artifacts remain readable. Earlier requirements without the current runtime binding need newly saved/reviewed versions before new execution. Immutable history is not rewritten.

The creation execution path is integrated. The original existing-checkpoint diagnosis/mutation endpoints retain their prior authored fixture behavior; the improve-mode recipe is a planning/fixture capability, not a newly qualified diagnosis engine. Actual scenario construction, experiment/evaluation ledgers and scientific family workflows remain subsequent increments.

This assumes a trusted, deployment-owned filesystem; mount packages read-only before production. Digest/path checks are not an OS sandbox, signature infrastructure or defense against a compromised trusted build. Future release/tenant identity, rights review, OCI asset packaging, provider-specific context limits, expert calibration and task/skill experiments need their own evidence. No arbitrary custom scripts or protected evaluation-set access is enabled.

Rejected alternatives: automatic directory discovery, self-approved skill metadata, loading every reference into each request, mutable "latest" recipes, automatic permission union, and executing scripts from Markdown. Revisit with independently demonstrated needs; retain version, scope and authority boundaries.

Verification and remaining work: [runtime readiness](../RUNTIME_READINESS.md).
