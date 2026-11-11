# Customer flow review — 7 November 2026

Update: the founder approved this full flow and authorized implementation. The reference below records the reviewed design; its former next-approval gate is satisfied. The new service/application increment and existing-dataset improvement extension are documented in ../docs/PROGRESS.md. These prototype files remain a design reference and are not the production app.

Founder decision: lock refined landing option 01 (Studio). Its typography, neutral palette, hierarchy and restrained motion are the visual foundation. The current selected files are recorded by SHA-256 in DESIGN_LOCK.json; subsequent intentional revisions need a new decision rather than silently changing the approved foundation.

This increment is a connected, local screen prototype and an overview of all screens. It is not the production dashboard, identity integration, permission system, provider runtime or dataset-release implementation. No deployment or spending is authorized. The next gate is review of this complete customer flow before broad application implementation.

## Flow and decision boundaries

| Screen | Customer sees/does | Exit or boundary |
|---|---|---|
| 01 Access | Sign-in layout, verification/recovery and invitation context | Demo entry only; real Firebase Google/email authentication remains later |
| 02 Projects | Empty state and a clear create-project action; existing-project variant | No invented customer portfolio, revenue or usage dashboard |
| 03 Dataset brief | Learning task, realistic inputs/targets, quantity, coverage, authorized example sources and intended use | Draft validation only; adding the included source never uploads a private file |
| 04 Requirement agreement | Read the interpreted task, hard gates, exclusions, source rights and version; specify a research spend ceiling | Requirement agreement and bounded research authorization are explicit; no unlimited/default budget |
| 05 Research | Meaningful status, unresolved questions and next action | No fabricated completion percentage or controls for internal swarms/models |
| 06 Sample review | Input, target and evidence together; record/category/project feedback and individual decisions | Direction acceptance is separate from production spending; material changes return to research |
| 07 Qualification | Fresh-case qualification and uncertainty separate from customer preference | Customer cannot run protected tests, alter thresholds or self-qualify a method |
| 08 Production authorization | Exact requirement/preview/policy/evaluator versions, quantity, rights, export scope and spend ceiling | Explicit approval, current versions and correct role required; stale/permission states visible |
| 09 Production & audits | Currently qualified count, accounting categories, audit checkpoints and hold/cancellation states | Progress may decrease after quarantine; no automatic release or false cancellation/refund promise |
| 10 Dataset delivery | Version, manifest, coverage/evaluation evidence, lineage, usage constraints, limitations and exports | Fixture download clearly contains only authored examples; data qualification does not establish model gains |
| 11 Organization | Workspace membership, proposed roles, invitations and retention preferences | Invite preview only; email domain alone never grants membership |

The overview places all eleven screens together. Reviewer controls outside the app let the founder step through time and inspect loading, error, empty, permission, stale-approval, hold and revoked-release variants. They are prototype controls, not customer tools or permission enforcement.

## Design choices

- Reuse local Geist Sans/Mono and the selected white/near-black foundation. Keep the landing files unchanged after locking.
- Use a compact workspace sidebar, consistent project context, clear headings, thin borders and one primary action. App scrolling stays native so records, forms and dialogs remain stable.
- Keep internal research coordination private. Customers control the deliverable, sources, review, constraints and authorization.
- Show a language-policy fixture as one integration example. All seven families remain in the brief selector and qualification plan; no other family is declared operational by this prototype. Rich-media inspector qualification remains later work.
- Require customer-entered research and production ceilings; show no invented prices or pre-authorized spend. Example quantities/counts are labeled illustrative, not defaults or measured results.
- Keep state only in this page session. No network writes, analytics, external asset loads, real credentials, provider calls, invitation emails, file uploads or backend APIs.

## Evidence

Source authority: current decisions, master brief, acceptance plan, compatible v3 customer journey and domain/approval contracts. The previously inspected public Attio workspace imagery informs information density and framing; no logged-in Attio access or copied brand assets are claimed.

Screens, review links, executed QA and screenshots are documented alongside the prototype in app-flow/. No written test or fixture state establishes production readiness.
