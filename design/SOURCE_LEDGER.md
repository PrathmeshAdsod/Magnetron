# Source ledger

Access date: 7 November 2026, Asia/Calcutta. All eight public references were rendered in the supported in-app browser. No login or private account was accessed. Web content was treated as reference data. No brand assets, marketing copy, fonts, customer logos, or paid templates were copied.

Desktop reference override: 1440 × 1000. Mobile override: 390 × 844. Desktop widths were also read from `innerWidth`. Captures use the browser's rendering/capture API; saved bitmap dimensions can differ from CSS viewport dimensions. Initial animation/reflow captures on Attio were replaced after settling. These are dated observations of public pages, not audits of the companies' products or logged-in applications.

| Reference | Actual observed composition and behavior | Borrow | Avoid | Evidence files |
|---|---|---|---|---|
| [Dub](https://dub.co/) — primary landing | Centered hero, small announcement pill, paired CTAs, spacious product preview, modular sections, fine boundaries. Computed hero Satoshi at 48px / 55.2px line height during inspection. Mobile stacks product selectors. Opened mobile navigation and observed Product/Solutions/Resources plus customer/pricing links. Scrolled to the Links section. | Calm CTA hierarchy, restrained canvas, product explanation through concrete UI | Gradients, logo walls, customer claims, fabricated operating metrics; unlabeled mobile button | references/dub-desktop.jpg, dub-mobile.jpg, dub-sections.jpg |
| [Attio](https://attio.com/) — primary future app reference | White surface, crisp compact nav, large centered sans hero, fine-bordered detailed product workspace, sidebar and records. Computed Inter Display, 69.33px desktop hero variant. Mobile collapses navigation, stacks an email/demo action, and adapts workspace presentation. Opened Platform menu and observed grouped categories. Rejected optional cookies. | Compact information hierarchy, navigation/record separation, readable application framing | Its agentic-revenue product scope, its customer metrics/logos, promotional gradient. Logged-in Attio was not accessed. | references/attio-desktop.jpg, attio-mobile.jpg |
| [Resend](https://resend.com/) | Dark split hero, large 96px Domaine heading, restrained sans supporting copy, expressive cube asset, CTA plus documentation. On mobile the cube precedes stacked content; button exposed as “menu”. Full DOM also showed SDK tablists. A first menu locator did not match its accessible name; no successful menu interaction claimed. | Concise explanation and disciplined separation of technical content | Dark brand, serif headline, decorative object, testimonial claims | references/resend-desktop.jpg, resend-mobile.jpg |
| [Cal.com](https://cal.com/) | Rounded inset neutral header, centered 80px Cal Sans headline with embedded media/status fragments, paired sign-up actions, ample whitespace, scheduling UI below. Mobile retains concise top CTA, collapses nav, and stacks identity-provider actions. | Comfortable whitespace and obvious next action | Embedded decorative headline objects, provider branding and scale claims | references/cal-desktop.jpg, cal-mobile.jpg |
| [Stripe](https://stripe.com/) → regional /in presentation | Strong left alignment, 48px Söhne hero, explicit CTA, navigation grouped by product; mobile shortens hero content and collapses menu. Supporting module text follows hero. | Precise section boundaries and technical information hierarchy | Gradients, brand color, numerical operating claims, copied product language | references/stripe-desktop.jpg, stripe-mobile.jpg |
| [Framer](https://www.framer.com/) | Dark, left-aligned 54px GT Walsheim hero, concise actions, large functional product/editor demo. Mobile stacks copy and turns the main product demo into a compact presentation. | Direct product framing and attention to responsive content order | Dark brand, glowing assets, decorative motion, website-building scope | references/framer-desktop.jpg, framer-mobile.jpg |
| [Supabase](https://supabase.com/) | Light view during this inspection. 46px Manrope hero, heading/support-copy split, bordered feature grid. Mobile stacks content and simplifies illustrative details. Skip link present in DOM. | Subtle borders, explanatory density, straightforward feature naming | Branding green, large feature-card wall, customer-scale claims | references/supabase-desktop.jpg, supabase-mobile.jpg |
| [Clay](https://www.clay.com/) | Inset rounded navigation, vivid illustrated hero, 88px Roobert VF headline, split text/action hierarchy. Mobile narrows and stacks hero with two prominent CTAs. | Confident type hierarchy and asymmetry | Decorative art, color palette, customer metrics/logos, application-workflow automation claims | references/clay-desktop.jpg, clay-mobile.jpg |

Paths above are relative to `design/evidence/`. Computed styles are measurements at inspection time, not font files licensed for reuse. Patterns were translated into original Magnetron copy and HTML/CSS/JS. The eight styles were not combined into a single visual collage.

## Local source and workflow ledger

| Source | Role | Verification/status |
|---|---|---|
| User's current request | Authorized scope and restrictions | Governing user instruction |
| 00_START_HERE.md; 02_CURRENT_DECISIONS.md; 01_MASTER_CODEX_PROMPT.md | Product, design, architecture and selection gate | Complete text read; archive hashes verified |
| 03_HARNESS_RESEARCH_AND_SKILLS.md; 04_ACCEPTANCE_AND_WORK_PLAN.md | Research governance and later acceptance gates | Complete text read; specifications, not executed tests |
| reference/Magnetron_Model_Access_ADR_v1.md | Shared external-inference execution design | Complete text read; not implemented or deployed |
| Compatible v3 domain, harness, future and ownership references | Domain specificity and future compatibility | Relevant sections/contracts read; old Temporal/AWS deployment decisions superseded |
| reference/ui/Magnetron_Landing_Standalone.html | Temporary content/interaction context | Inspected markup/content/interaction code; not reused as fidelity target |
| .agents/skills/magnetron-design-research | Discovery and visual review workflow | Applied; all reference observations scoped to actual access |
| .agents/skills/magnetron-release-review | Evidence and honest-readiness review | Applied to this bounded visual gate; no product-release approval |
| runtime_skill_templates/* | Planned runtime methods/governance | Read; retained unchanged and unqualified; no loader/executable authority inferred |
| Sites local-only workflow | Buildless local preview | No Site registration, deployment, hosting manifest, or cloud account created |

Current cloud pricing, model identities, provider terms, SDK versions, and deployment limits were not needed for this prototype gate and were not researched or asserted as current facts. Their verification belongs before the corresponding implementation/provisioning gate.

## Browser limitation and recovery

The in-app browser completed public-reference discovery. Its local full-page capture later produced incorrect scale/dimensions, followed by capture failures. Those prototype captures are excluded from final evidence. After the user explicitly authorized scoped Chrome control, local prototype QA and final screenshots moved to the connected Chrome using supported controls, with actual CSS viewport dimensions measured. No alternate control mechanism, browser-policy bypass, unrelated tabs, or account access was used.

## Studio refinement sources — 7 November 2026

- https://vercel.com/font and https://github.com/vercel/geist-font: inspected official descriptions, installation route and OFL licensing. Selected Geist Sans and Geist Mono variable WOFF2 files from the official `geist` npm package at exact version 1.9.2. Font files are unmodified; license included. This is a design choice, not a claim of objectively best typography.
- https://github.com/darkroomengineering/lenis: inspected current primary setup/settings, reduced-motion behavior, anchor integration, nested-scroll considerations and MIT license. Bundled exact `lenis` version 1.3.27 as a local ES module with its recommended stylesheet. Our code keeps focus/hash behavior explicit, excludes nested controls, pauses the engine for dialogs, and disables it for reduced motion or narrow/coarse-pointer layouts.
- https://registry.npmjs.org/geist/1.9.2 and https://registry.npmjs.org/lenis/1.3.27: exact package metadata and tarballs. SHA-512 integrity verified before extraction; selected asset SHA-256 records retained in prototypes/assets/vendor-manifest.json. No package installation scripts were run. No private data or account credentials were sent.

These dependencies serve only the selected local landing preview. They do not change the platform HLD, runtime skills, approval boundaries, product availability, or research claims.
