---
name: magnetron-design-research
description: "Inspect Magnetron design references and create browser-verified landing alternatives. Use before landing or app visual decisions; not for unapproved deployment or claiming unvisited UI facts."
---


# Source-grounded design exploration
## Inputs
Current decisions, approved reference URLs, temporary HTML, available browser capabilities.
## Procedure
1. Read design/scope decisions. Discover real browser capabilities; request scoped Chrome/login help only if necessary.
2. Inspect all accessible approved references at desktop/mobile widths. Record exact URL/date/viewport and screenshots. Do not conflate inferred behavior with observed interaction.
3. Extract composition, type scale, rhythm, nav behavior, CTA hierarchy, responsive rules, and accessible focus from evidence. Primary direction is Dub landing/Attio app; others supplement.
4. Produce three original monochrome runnable HTML/CSS/JS concepts with different hierarchy/composition, accurate synthetic-data copy, simple wordmark, and no decorative images or fabricated claims. Existing HTML may be replaced.
5. Render each, test nav/forms/keyboard/overflow/reduced motion, inspect screenshots, and repair. Label demo state and local-only submission.
6. Present alternatives and trade-offs; stop for selection. Do not implement production dashboard yet.
## Outputs
Design-source ledger, screenshots, three local previews, observed checks, recommendation, explicit selection request.
## Stop / failure conditions
Blocked reference: report and continue independent work, not invent an inspection. Required browser capability absent: request setup and do not claim rendered QA. Publishing or private account mutation requires separate approval.
## References
Read `references/review-checklist.md` for the comparison record. This is an authored workflow, not a preselected visual design.
