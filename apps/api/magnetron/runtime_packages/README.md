# Runtime instruction packages

These six `0.1.0` directories are versioned snapshots of the repository's authored runtime skill templates. They are instruction data, unqualified for scientific efficacy. Codex development skills live separately under `.agents/skills/`; neither collection is automatically discovered by this application.

`manifest.json` pins a plain UTF-8 `SKILL.md`, known planning-interface schemas, applicability and optional reference file/line-section identities. The manifest grants no review status, permission, spend, execution or release authority. Its exact bytes must match a separately maintained `SkillReview` registration in `runtime_catalog.py`.

The loader never follows Markdown links, loads scripts, resolves arbitrary module paths, fetches URLs, installs dependencies or accesses credentials. It supplies selected instruction/reference text under external platform limits. Provider invocation and budgets remain controlled by the existing execution service.

## Changing a package

1. Author a new version directory rather than editing an approved/deployed package. Keep references concise and explicitly selected; original templates may evolve separately.
2. Confirm source provenance/usage scope. Client material belongs only under `projects/<project-id>/<skill-id>/<version>/`; it cannot enter shared authored registrations. Never copy private content into shared examples or tests.
3. Review instructions, known schemas, applicability, file safety and line intervals. Compute exact file/section SHA-256 and byte sizes, then the final manifest SHA-256.
4. A trusted code change adds/revises the external review registration. Status starts at the supported fixture-only level. No request or package field can approve itself or choose a new executable handler.
5. Update the intended pinned recipe, run applicable loader/security/regression checks, and record scientific experiments separately. A code or content review is not an efficacy result.
6. Save/review new affected requirements. Changed recipe, review or policy bindings cannot inherit old grants. Keep old artifacts/versions for their authorized retention period.

Current registrations are authored internal fixtures, not examples of completed proprietary-client onboarding. Real rights review, authenticated reviewers, production promotion, package signing/build integrity and read-only container packaging require subsequent implementation/qualification.

See [ADR-007](../../../../docs/decisions/0007-controlled-runtime-packages.md) and [runtime readiness](../../../../docs/RUNTIME_READINESS.md).
