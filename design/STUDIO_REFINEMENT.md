# Studio refinement — 7 November 2026

The founder chose 01 and requested better typography, mouse scrolling, animations and effects. Scope is a focused polish of the selected local HTML/CSS/JS landing page. It does not implement the production application or authorize deployment.

## Changes and rationale

| Change | Reason and limits |
|---|---|
| Local Geist Sans 1.9.2 variable font; Geist Mono for technical labels | A coherent, precise type system for the headline, reading copy and product sample. Responsive sizes, weights, tracking and line height adjusted together. No remote font dependency. Original font binaries and OFL license retained. |
| Pinned local Lenis 1.3.27 | Gentle wheel easing on wide layouts with a fine pointer. Real native scrolling underlies the effect; keyboard controls and hash/focus navigation remain explicit. Touch/narrow layouts use native scroll. MIT license retained. |
| One-time entrance/reveal motion | Brief hero sequence and staggered section entrances. Only not-yet-visible content is initially hidden; focused content stays visible. No animated business metrics, fake task progress, scroll-jacking sections or unbounded decorative motion. |
| Subtle interaction effects | Button/arrow movement, crisp borders, file-card elevation, active navigation, a restrained reading-progress line, and a quiet scrolled-header treatment. Monochrome palette and product composition remain intact. |
| Reduced-motion control | Device preference is authoritative. An additional page-session toggle disables motion and destroys the smoothing engine; it never overrides a device request for reduced motion. No preference persistence or account settings. |
| Modal/keyboard integration | Page easing pauses behind a dialog while its own scrollbar stays native. Pointer and keyboard interaction take priority over lingering inertia. Tab wrapping, Escape, validation and focus restoration retained. |

## Dependency provenance

Official npm tarballs were verified against registry SHA-512 integrity before extracting only the required assets. `prototypes/assets/vendor-manifest.json` records versions, origins and file SHA-256 hashes. The local page's CSP still disallows fetch connections and form submission. No new third-party runtime request is introduced.

Primary sources: [Geist](https://vercel.com/font), [official font repository](https://github.com/vercel/geist-font), [Lenis documentation/source](https://github.com/darkroomengineering/lenis). These support the dependency selection and behavior, not Magnetron product efficacy.

## Verification

The actual browser results and screenshots for this refinement are in `evidence/studio-polish/`. The original three-option QA is retained in QA.md as the earlier increment. Browser evidence is Chromium viewport/interaction testing, not physical-device, Safari/Firefox, or assistive-technology certification. Live provider execution, backend behavior and scientific quality remain unimplemented and unmeasured.

Executed results:

- Seven observed CSS widths: 320, 390, 768, 802, 1024, 1440, 1920. No element/document horizontal overflow found. The requested 801 override rounded to 802 in the browser and is recorded at its observed size.
- Computed heading family is Geist; annotation family is Geist Mono. Both WOFF2 files return HTTP 200 locally. The browser reported no font or script warnings/errors in the final check.
- Real mouse-wheel input changed the page scroll position with the easing engine active. The header/progress treatment followed scroll position. Active navigation followed sections and cleared correctly at the hero.
- Mouse hover on a family row produced the intended 2px arrow transform. Selecting all seven families updated the scope detail. No capability qualification is implied.
- Reduced-motion toggle changed the engine to native scrolling, removed pending reveals and produced `animation: none` and zero transition duration. Re-enabling restored the easing engine. Device-preference conditional logic/CSS was inspected; an OS preference change was not emulated.
- On a 650px-tall desktop viewport, wheel input scrolled the dialog from 0 to 8px while the underlying page stayed at the same position. Wheel input outside the modal also left the page unchanged. Closing resumed the engine. Forward/backward Tab, Escape and opener focus restoration passed.
- Mobile navigation, Escape focus, anchor focus, skip link, FAQ keyboard disclosure, feedback error/save, and required-input/draft request states were exercised. Mobile form inputs use 16px type.
- Computed default-state text contrast checks returned no failures on desktop or mobile at the same thresholds documented in QA.md. No independent accessibility certification is claimed.
- `node --check design/prototypes/studio.js` passed. Local asset hashes match the pinned manifest. No paid service, provider quota, cloud resource, deployment, or private-data transfer was used.

Final evidence: `desktop.jpg`, `mobile.jpg`, `coverage-desktop.jpg`, `delivery-desktop.jpg`, `request-mobile.jpg`, `viewport-checks.json`, and `interactions.json` under `evidence/studio-polish/`. One attempted full-page capture timed out; it is not counted as passed evidence. Final screenshots use actual viewport captures.
