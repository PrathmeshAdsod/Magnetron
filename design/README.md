# Magnetron landing and customer-flow review

The [current landing](http://127.0.0.1:4173/) uses the founder-directed Primark-inspired appearance. See [the redesign record](landing/README.md) for the references and browser checks. The earlier comparison and full-flow walkthrough are also available on the same local server.

Run the design server from the workspace root.

```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory design
```

## Earlier landing review

The [comparison page](http://127.0.0.1:4173/landing-comparison.html) contains the three original HTML/CSS/JS alternatives. Studio (01) was selected and refined with locally bundled Geist fonts and Lenis scrolling.

- http://127.0.0.1:4173/prototypes/01-studio.html
- http://127.0.0.1:4173/prototypes/02-editorial.html
- http://127.0.0.1:4173/prototypes/03-evidence.html

The HTML files also open directly. The local server is preferable for consistent browser security behavior. Stop the server with Ctrl+C in its terminal.

`build_prototypes.py` generated the original concept HTML and shared content fragments in `prototypes/`. The current landing is authored in `index.html` and `landing/landing.css`.

Studio-only typography/effects live in `prototypes/studio.css` and `prototypes/studio.js`. Vendored fonts, Lenis, licenses, exact versions and SHA-256 records live in `prototypes/assets/`. See STUDIO_REFINEMENT.md for the rationale and executed checks. Scroll easing applies to desktop fine-pointer input; touch stays native. The footer's Reduce motion toggle disables effects for the page session and honors the device's reduced-motion preference.

Try the family explorer and FAQ on each option, the review widget on Studio/Evidence, the four package tabs on Evidence (including arrow keys/Home/End), and the local request dialog. Form inputs never leave page memory. No local storage, analytics, remote fonts, provider calls, auth, or backend are connected. `connect-src 'none'` and `form-action 'none'` further constrain the landing prototypes.

`DESIGN_LOCK.json` records the original Studio (01) approval and the SHA-256 hashes of its source files and assets.

The next review is ready at http://127.0.0.1:4173/app-flow/: eleven screens together, each opening into a connected walkthrough with 45 selectable state variants. Begin at http://127.0.0.1:4173/app-flow/app.html?screen=access. See `APP_FLOW_REVIEW.md` for decision boundaries and `app-flow/QA.md` for executed browser checks and limitations.

The founder approved the full customer flow and authorized implementation. These files remain the approved local design reference. The first service-backed app increment is at http://127.0.0.1:5187/; see ../README.md and ../docs/PROGRESS.md. Backend foundation, live research and deployment retain their separate gates in the supplied brief.
