# Magnetron app appearance study

8 November 2026. The three directions share the built workspace, content, responsive breakpoints, navigation and form controls. The review toolbar sits outside the app. Open the [comparison board](http://127.0.0.1:4173/appearance/gallery.html) to select a preview.

| Reference | Observation | Magnetron proposal |
|---|---|---|
| Publishing | The public Financial Times homepage rendered with an HTML canvas of RGB 255, 241, 229 and a lead heading using FinancierDisplayWeb with a serif fallback. The Origami site redirected to sign-in. The homepage supplied the visual evidence. [Financial Times](https://www.ft.com/) | Folio uses a cooler ivory, mulberry controls and locally available Georgia for large headings. Geist serves records and forms. |
| Financial services | Wise’s public Direction page pairs dark and pale greens in its navigation. Its selected Direction control and neighboring Inspiration control are visually distinct. The private Docs area was outside this inspection. [Wise Direction](https://wise.design/direction) | Juniper concentrates forest green on the next-action panel. A mint button draws attention to the action. Selected navigation uses a lighter sage fill, an inset rule and heavier text. |
| Automotive | The Porsche Design System v4 motion guide assigns a short duration to hover and a longer duration to larger transitions. The inspected page rendered on a light neutral canvas. [Porsche motion guidance](https://designsystem.porsche.com/v4/emotion/motion/usage/) | Graphite uses 120 ms border and surface transitions. Juniper uses 170 ms and a two-pixel directional arrow on button hover. Folio uses 190 ms and an underline on button hover. These timings are proposals for Magnetron. |

Desktop reference observations used a 1280 × 720 CSS viewport. Narrow observations used 390 × 844. The six captures are under `evidence/ref-*`. The earlier eight-reference design research, including Attio’s public workspace framing, is in [the original source ledger](../SOURCE_LEDGER.md).

**Selection considerations**

- Graphite gives navigation the most visual weight and stays closest to the approved monochrome identity.
- Juniper makes the next action easiest to locate on the overview. Its larger green panel has the strongest brand presence. Repeated use should stay limited to the principal action area.
- Folio suits document and evidence reading. Its serif hierarchy feels more editorial and creates the largest typographic departure from the current app.

All three use native scrolling with a thin reading-position line. Reduced-motion CSS hides that line and removes control transitions and transforms. The system preference itself was not toggled during QA.

**Verification**

Chrome rendered each direction and the current UI at 1440 and 320 CSS pixels. The sampled overview landmarks kept the same desktop geometry. The viewport checks found no horizontal page overflow. Keyboard focus was visible on the choice controls. The overview action opened the advanced workflow, a subsequent theme switch preserved the active screen and scroll offset, and Sources & context loaded. The sample uses captured local reads for one fictional project, with network connections disabled in the workspace frame. Form submissions and downloads are outside this visual study.

The sampled text/color pairs measured at least 5.74:1. The recorded results cover those pairs and the exercised views. Full product accessibility testing belongs to implementation of the selected direction. All 15 current app source hashes matched the previous verification manifest, as did the 13 locked landing files. See [browser measurements](evidence/browser-checks.json) and [palette checks](evidence/verification.json).

To serve the study again from the repository root, use `.venv/Scripts/python.exe -m http.server 4173 --bind 127.0.0.1 --directory design` when that port is free. The captured sample runs without an API process.
