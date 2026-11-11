# Sources and evidence boundaries
Prepared 7 November 2026.

## Product authority
The current founder conversation and retrieved context establish the scope, release sequence, budget/API-only constraints, curated model-pool target, design preferences and review process. Prior files are included with precedence and SHA-256 hashes in `REFERENCE_MANIFEST.json`. They are proposals/specifications, not external validation of Magnetron.

## Official documentation inspected for this handoff
- https://learn.chatgpt.com/docs/build-skills — inspected 7 November 2026. Supports Codex skill folders, required name/description metadata, optional references/scripts and repository `.agents/skills` discovery. Does not implement a Magnetron runtime skill loader.
- https://learn.chatgpt.com/docs/agent-configuration/agents-md — inspected 7 November 2026. Supports project instruction discovery and layered guidance. Keep root guidance small; respect existing environment instructions.
- https://help.openai.com/en/articles/20001277-using-the-built-in-browser-in-the-chatgpt-desktop-app — inspected 7 November 2026. Supports browser/Chrome use subject to available features and permissions; credentials entered in the browser, not chat. No claim is made that the user's current Codex session has this access.

## References for Codex to inspect next, not reverified as implementations here
The eight websites are user-selected design targets. They were not newly visually inspected while preparing this package. Codex must inspect current rendered pages and record access limitations.

The provider/cloud/SDK/source links in the Model Access ADR are implementation research leads. Recheck their current terms, limits, versions and behavior before use. This package intentionally contains no claimed current price table or unverified top-twenty model list.

## Validation actually done here
Package structural checks: required files present, JSON parseable, eight SKILL.md frontmatters well formed, local Markdown reference targets resolve, copied files match source hashes, archive integrity, and no packaged fonts or generated credentials. These checks are executed by the package authoring process and recorded in `PACKAGE_VALIDATION.json`.

No product implementation, browser/UI acceptance test, live model comparison, scientific experiment, cloud deployment, security certification, customer validation or cost/latency benchmark was performed to create this package. Existing HTML was included as reference, not re-rendered or requalified here.
