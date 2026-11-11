# Magnetron — connected customer flow prototype

Landing direction 01 is approved and locked in ../DESIGN_LOCK.json. This folder is the next **design review**, before broad production dashboard implementation. It contains eleven connected screens and 45 selectable state variants, plus a full-flow overview using actual browser screenshots.

Use the existing local server from the workspace root:

```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory design
```

- Full flow together: http://127.0.0.1:4173/app-flow/
- Guided entry: http://127.0.0.1:4173/app-flow/app.html?screen=access
- Sample inspector: http://127.0.0.1:4173/app-flow/app.html?screen=review
- Audit hold: http://127.0.0.1:4173/app-flow/app.html?screen=production&state=hold
- Stale approval: http://127.0.0.1:4173/app-flow/app.html?screen=approval&state=stale
- Read-only role: http://127.0.0.1:4173/app-flow/app.html?screen=review&role=viewer

The top review toolbar is outside the proposed customer interface. Use it to jump between screens, inspect variants, select an example role, or advance an internal/time-dependent stage. No timers pretend to complete research or production. Customer actions within the app have their own labels, validation and confirmation dialogs.

Follow the customer path: demo entry → empty projects → dataset brief and included source → requirement agreement and entered research ceiling → research status → sample review → fresh qualification → separate production authorization → production/audits → delivery. Organization settings are accessible throughout. Approve direction only after all three example records are reviewed; project/category feedback requires scope confirmation and does not accept other records. Requested revisions block acceptance of the prior preview. Use the review controls to inspect the later qualified/released example states.

All data, statuses, example quantities and production counts are illustrative. Only the included fixture ZIP is a real local artifact; it contains exactly the three authored records displayed by the inspector, and an honest evidence/limitations note. Rebuild it with:

```powershell
python design/app-flow/build_fixture.py
```

No real credentials, authentication service, uploads, invitations, spending, provider jobs, release controller, tenant-security enforcement or production APIs are connected. State lives only in page memory and resets on reload. Roles/disabled controls demonstrate the intended UX; they are not backend security. No account or cloud settings change.

Source: `screens.js` owns screen metadata/markup, `app.js` owns local interactions, `styles.css` owns shared visual tokens/layout, `board.js`/`board.css` own the full-flow overview. Local Geist fonts are reused from the locked landing assets. App scrolling is native. No new runtime dependency was added.

See ../APP_FLOW_REVIEW.md for decision boundaries and QA.md for actual verification and limits. Next gate: founder reviews the complete application flow before production UI implementation.
