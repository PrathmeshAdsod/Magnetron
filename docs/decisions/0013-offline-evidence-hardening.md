# ADR-013 — exact arithmetic and scoped source support

8 November 2026. Bug fixes within the authorized offline product. No new vendor, billable call, data egress, deployment, migration or permission grant.

## Problems and corrections

Five authored regressions reproduced false acceptance before the change: a large integer sum rounded away a missing unit; nested DOCX table-cell content was omitted for two wrapper types; a claim could use a passage retrieved for another need; reassessment accepted a historical annotation with that wrong assignment. `evidence/offline-hardening/reproduced-before.xml` intentionally records five failing tests, not current acceptance.

Use exact rational accumulation for declared sum checks rather than a floating-point accumulator. Integers stay exact; finite floats retain the binary value supplied to the evaluator. Any approximation requires the reviewed explicit tolerance. Boolean and nonfinite aliases remain forbidden. This is an arithmetic contract, not accounting/financial or scientific qualification.

The verifier browser forms validate JSON syntax but transmit the original text. Parsing then stringifying would round large integers and erase integer/float literal distinctions. Exact owner definition review uses a server-produced JSON string rather than a lossy JavaScript object rendering. The separate rights checkbox stays outside authored definition authority; draft text cannot supply it. No new endpoint or executable verifier is added.

Retain a need-to-selected-chunk mapping alongside the shared bounded pack. Assignment and reassessment require the exact need, source, chunk, digest and quote. A single chunk can legitimately serve multiple needs when retrieved for each; its text appears only once. The mapping indexes selected chunks and does not introduce additional source text or bypass top-k/context limits. Historical invalid assignments become unknown rather than inherited passes. The form filters by need, clears quote/relation/confirmation when the assignment changes, and clears stale state on record/checkpoint changes.

DOCX extraction accounts for every supported text-bearing node in the main body. Unsupported nested blocks whose text would be omitted reject extraction; supported inline wrappers still retain text. Equations, symbols and external/dynamic content outside this envelope require a reviewed narrowed text copy. Source eligibility now checks the pinned parser/image/policy environment for ingested documents. After correction, re-ingest and review replacement sources; changing the parser cannot preserve an old extraction's current eligibility.

## Compatibility, alternatives and containment

No database migration. Existing source/verifier/workflow history is preserved; affected currentness/approval gates hold. Old snapshots and review deliveries remain historical evidence. Reusing an old result, silently repairing immutable data or accepting approximate arithmetic would hide the defect; those alternatives are rejected. There is no auto-reingestion, auto-activation, live research or data transmission.

Primary sources are recorded in SOURCE_LEDGER.md. Existing stdlib functionality and the pinned parser dependency are sufficient; no new dependency is introduced. The parser image was rebuilt from trusted code with the existing cached hash-locked dependency layer. Executed tests, browser checks, recovery and limits are recorded in OFFLINE_HARDENING_REVIEW.md and its evidence manifest. If further real formats or domain-specific arithmetic are needed, extend a reviewed contract and qualify fresh cases rather than broadening a parser or criterion silently.
