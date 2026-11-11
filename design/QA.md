# Executed verification — design gate only

Studio was subsequently selected and polished. See STUDIO_REFINEMENT.md and evidence/studio-polish/ for the current Studio typography, motion and interaction evidence. The table below records the earlier three-option increment; its other two alternatives remain available for reference.

7 November 2026. Result: three local landing concepts are ready for founder comparison. Production UI implementation remains gated on selection. This is not product, scientific, security, or production-release certification.

## Checks actually run

| Check | Executed outcome | Evidence |
|---|---|---|
| ZIP integrity and extraction | CRC passed; all 44 manifest hashes match; no pre-existing files overwritten | Discovery command result; FILE_MANIFEST.json |
| Prototype build | `python design/build_prototypes.py` emitted exactly three HTML alternatives | prototypes/01-studio.html, 02-editorial.html, 03-evidence.html |
| JavaScript syntax | `node --check design/prototypes/interactions.js` passed | Command exit 0 |
| HTML structure and links | Executed inline Python HTMLParser check: exactly three alternatives, one h1 each, unique IDs, all fragment targets resolve, all input/select/textarea controls labeled, no remote src/href/action endpoints | evidence/static-checks.json |
| Local HTTP | GET Studio returned HTTP 200; all three pages loaded in Chrome | Local server at 127.0.0.1:4173 |
| Responsive geometry | All three at CSS widths 320, 390, 768, 1440, 1920; narrow height 844, other height 1000. No overflowing element or document horizontal overflow found in 15 combinations | evidence/viewport-checks.json |
| Desktop/mobile visual inspection | Reviewed actual Chrome screenshots of each hero and complete pages; content order, whitespace, navigation, demos, sections and footer inspected | evidence/prototypes/*-desktop.jpg, *-mobile.jpg, *-full-desktop.jpg, *-full-mobile.jpg |
| Navigation | Every main desktop anchor on every concept changes to the correct section and moves keyboard focus there. Mobile menus open with Enter and close on anchor selection; Studio Escape closes and restores toggle focus | evidence/navigation-checks.json, interaction-checks.json |
| Skip link and keyboard focus | All three: Shift+Tab exposes the skip link with solid focus outline; Enter focuses main. No positive tabindex values | evidence/keyboard-checks.json |
| Dialog focus | All three: backward/forward Tab wrap within request controls; Escape closes; focus returns to opener. Explicit focus wrapping added after the first browser check escaped to browser chrome | evidence/keyboard-checks.json |
| Request states | Empty required input blocked on Studio; invalid email blocked on all three; valid example details produce an explicitly unsent draft; Edit draft returns focus to email. No real contact submission | evidence/interaction-checks.json, request-draft-mobile.jpg |
| Family explorer | All seven buttons on all three pages select and display the corresponding scope. Planned/unqualified status remains explicit | evidence/interaction-checks.json |
| FAQ | Native details expand using Enter on all three | evidence/interaction-checks.json |
| Sample feedback | Studio requires a direction before save, then stores direction/comment in page-session state; Evidence direction state updates. No production authorization occurs | evidence/interaction-checks.json, 01-feedback-mobile.jpg |
| File tabs | Evidence: all four tabs render exactly one panel and one tab stop; ArrowRight/Home/End move selection and focus | evidence/interaction-checks.json |
| Text contrast | After darkening small labels and secondary text, computed foreground/background checks found zero failures at 4.5:1 for ordinary text and 3:1 for large text in the default visible states of all three | evidence/contrast-checks.json |
| Motion | CSSOM inspection confirms reduced-motion media rule disables transitions/animations and uses instant anchor scrolling; zero CSS-animated elements in observed default states | evidence/motion-checks.json |
| Console | Final local console check recorded separately | evidence/console-checks.json |
| Comparison page | Exactly three options; no missing screenshot assets; no horizontal overflow at 1440 and 390. Three concept tabs and the comparison retained in Chrome for review | evidence/comparison-desktop.jpg, comparison-mobile.jpg |

## Corrections made during review

1. Darkened small supporting labels that were below the selected contrast thresholds.
2. Made the main landmark a focusable skip-link destination.
3. Added explicit request-dialog Tab wrapping, then verified forward/backward wrapping and Escape restoration on all three concepts.
4. Replaced invalid in-app-browser prototype captures with verified Chrome screenshots after scoped user authorization. The in-app browser's capture failure was not treated as a passed screenshot test.

## Limits

- Mobile tests are Chromium viewport tests, not physical iOS/Android or Safari/Firefox acceptance.
- The reduced-motion preference was **not toggled at OS level or emulated** by the available browser API. Its conditional CSS was inspected; this is not a claim that preference emulation was run.
- Contrast inspection is a computed-style check for ordinary opaque text/surfaces, not an independent accessibility audit or certification. Screen-reader behavior was not tested with assistive software.
- All dataset records, research briefs, manifests, reviews and proposed export profiles are illustrative. No live inference, dataset qualification, downstream learning experiment, runtime skill loader, tenant/security backend, authenticated workflow, cloud deployment, pricing validation, or production load test is implemented here.
- No spend, provisioning, external deployment, account mutation, private-data upload, or provider quota use occurred. Chrome control was limited to the local Magnetron previews after user permission.

## Next gate

Founder chooses Studio (01), Editorial (02), or Evidence (03). Then implement that production landing direction and present the coherent application flow for its own approval. The remaining implementation gates in 04_ACCEPTANCE_AND_WORK_PLAN.md stay intact.
