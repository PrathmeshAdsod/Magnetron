# Executed UI verification — customer flow review

7 November 2026. This increment is a local, connected screen prototype for founder review. Passing these checks does not qualify an authentication system, dataset, research method, backend authorization boundary or production service.

## Results

| Executed check | Result | Evidence |
|---|---|---|
| Locked landing | All 13 source/assets match the founder-approved SHA-256 record; no landing file changed | ../DESIGN_LOCK.json |
| JavaScript syntax | Node `--check` passed for app.js, screens.js and board.js | Command exit 0 |
| Screen render | Eleven screen routes rendered; one h1 per screen; default input controls labeled; no page console warnings/errors during initial render checks | Browser observations; screenshots/ |
| State coverage | All 45 variants opened through the actual state selector; no page script errors | evidence/state-coverage.json |
| Responsive geometry | 11 screens × widths 320, 390, 768, 1440 = 44 checks; final run found no document overflow or unexpected overflowing element | evidence/responsive.json |
| Text contrast | Default views at 390 and 1440 = 22 computed foreground/background checks; no ordinary-text/large-text threshold failures | evidence/contrast.json |
| Intake | Missing source-use confirmation blocks continuation; all seven family options display; included authored source can be added without opening/uploading a private file | evidence/journey-checks.json |
| Research permission | An entered ceiling and explicit checks are required; confirmation moves only to a local research-status view | evidence/journey-checks.json |
| Feedback scope | Missing direction rejected. Project-wide scope requires confirmation and does not accept other records. All three records can be reviewed independently | evidence/journey-checks.json |
| Sample direction | Acceptance leads to pending fresh qualification, not production; pending qualification shows a disabled production action | evidence/journey-checks.json |
| Revisions | Revision request returns to research context; prior preview acceptance is blocked while revision is pending | evidence/exception-checks.json |
| Production permission | Independent cap and version/rights/spend checks plus confirmation required. Stale/read-only states effectively disable the form through native disabled fieldsets | evidence/journey-checks.json, exception-checks.json |
| Audits and cancellation | Pause has explicit confirmation; cancellation stays requested/reconciling; audit hold changes illustrative qualified count from 600 to 580 | evidence/journey-checks.json |
| Export eligibility | Revoked-release and read-only scenarios disable export; ineligibility remains when navigating away/back in the current preview session | evidence/exception-checks.json |
| Fixture download | Clicked the actual download link in Chrome. Download matches the served ZIP; CRC, manifest hashes and exactly three records verified. Records are the inspector's exact authored fixtures | evidence/download-integrity.json; build_fixture.py |
| Invitations | Preparing an invitation shows a local draft; no email is sent or membership created | evidence/journey-checks.json |
| Keyboard | Modal forward/back Tab wrapping and Escape exercised. Mobile menu wraps within the sidebar, Escape closes and returns focus to its toggle | evidence/journey-checks.json, mobile-keyboard.json |
| Inspector/settings tabs | ArrowRight and Home switch inspector tabs with matching focus/selection; End and Home do the same for organization tabs | Live Chrome observations |
| Full-flow overview | Eleven linked cards and eleven loaded screenshots; no broken images or document overflow at 320/1440. Sample-review card opens the correct connected screen | evidence/full-flow-overview.jpg; live Chrome observations |

Corrections during review: constrained the narrow settings grid and tab widths; made the mobile backdrop non-focusable; added sidebar scrolling and explicit menu close/focus wrapping; preserved viewed exception states on navigation; blocked accepting a superseded preview; kept broad feedback from marking other records accepted.

## Evidence classes and limitations

- **Implemented/tested:** local navigation, screen/state rendering, page-session forms, confirmation dialogs, scoped feedback UI, role/disabled-control demonstration, local fixture export and artifact integrity.
- **Mocked:** accounts/members, project status, qualification/production/release state, authorization references, counts and all scientific evidence status. Demo cap inputs used during QA are authored test values, not permission to spend.
- **Not implemented or tested:** real Firebase identity, server-side membership/tenant enforcement, approval integrity/races, spend accounting, database/outbox/Cloud Tasks, providers, runtime skills, scientific qualification, actual production, retention/deletion, real invitations or cloud deployment.
- Roles and state variants are editable prototype parameters. They illustrate the intended UX and are not a security boundary. Backend checks remain mandatory at the later implementation gates.
- Browser testing is connected Chrome with responsive CSS viewports. No physical device, Safari/Firefox, screen-reader software or independent accessibility certification was used.
- Text contrast checks cover ordinary opaque surfaces/text. They are not a comprehensive accessibility audit. App scrolling is native; no animated status/progress is simulated. Reduced-motion CSS disables the short hover transitions; an OS preference change was not emulated.
- The fixture ZIP contains no customer data, provider receipts, measured quality results or actual model-learning evidence. Its three groups are illustrative, not a useful scientific split.

## Review gate

Review the complete flow together at index.html, then try the connected app.html walkthrough. Founder approval of the sequence and decision boundaries is required before broad dashboard implementation. No public deployment, spend, external data transfer or account mutation occurred.
