# Adversarial design review and residual weaknesses

Status: manual reasoning review of this proposal and the inspected local foundation. **These are attack/failure scenarios and required tests, not executed penetration tests or demonstrated mitigations.** No agents, providers, customer accounts, media pipelines or cloud resources were run for this review.

P0 denotes a permission, integrity, critical correctness or release boundary that must hold before the affected capability is offered. P1 denotes a material quality/generalization/economics risk requiring evidence and an explicit support limit. A table entry is not proof the control works.

## 1. Attempts to break the design

| ID / priority | Failure or attack | Required control and verification | Residual uncertainty |
|---|---|---|---|
| R01 · P0 | A private document tells the model to send its contents in the next public search query | Separate public-query policy, data scopes, server-side tool authorization and egress; adversarial text/image/audio/tool-output tests | Content detection cannot eliminate all injection; prompts are not an access boundary |
| R02 · P0 | A source passes domain allowlisting but is wrong, compromised, inapplicable or a derivative summary | Preserve origin/edition, authority/applicability review, original evidence and conflicts; test plausible wrong allowed-host sources | An authoritative host is not universal truth or completeness |
| R03 · P0 | Fresh capture time makes an obsolete rule look current | Separate capture/publication/effective/availability dates and source-completeness obligations; test backdated, future-effective and superseded cases | Current/historical completeness can require domain expertise; a recent search cannot certify it |
| R04 · P0 | A customer changes project IDs to retrieve another project's source, embedding, cache, trace or export | Enforce explicit membership and purpose at every data path; scope indexes/object access/cache keys; test same-account unjoined projects and pooled context | Current local/RLS tests are not hosted identity/object/queue qualification |
| R05 · P0 | A generator reads protected targets through research memory, retrieval, exemplars or logging | Separate roles/stores/indexes and versioned split/group policies; audit all indirect paths with canaries | Public/pretraining contamination is not fully observable; document limits and use fresh tasks |
| R06 · P0 | A coding agent edits graders, finds reference fixes, installs a forged dependency or escapes execution isolation | Reviewed clean sandbox, protected grading and restricted network/files/process/resources; task/verifier and escape tests | Safe arbitrary-code execution remains an implementation/qualification blocker |
| R07 · P0 | Repeated queue/SDK retries purchase duplicate work after an ambiguous timeout | Durable logical intent, one attempt controller, reservations/receipts/reconciliation, callback dedup and unknown exposure | Exactly-once external billing is not promised |
| R08 · P0 | A late result becomes accepted after cancellation or source/permission revocation | Recheck authority/versions before acceptance; quarantine late outputs and retain settled/unknown cost honestly | Already exported files cannot be forcibly recalled; impact/notification procedures are needed |
| R09 · P0 | A provider fallback changes model, privacy, quality or price behind a stable route name | Explicit eligible routes and requested/observed identities, no unqualified fallback; test opaque/mismatched receipts | Aliases/opaque state may prevent strong identity claims; mark unknown or hold |
| R10 · P0 | An authentic citation is unrelated to the claim or refers to the wrong edition | Claim-to-original-span support plus temporal/jurisdiction review; citation permutation/edition corruption tests | Entailment models and source documents can both be wrong |
| R11 · P0 | The judge accepts because it sees the generator's intended label or recognizes its own style | Blind identity/intention, separate reference access, order/style controls and independent meta-evaluation | Shared model biases can remain; panels are not guaranteed independent |
| R12 · P0 | A hard task is "solved" by grading an unstated requirement or rejecting a valid alternative | Independent task/oracle review, explicit equivalence classes and defect adjudication; test oracle-bug and alternate-valid controls | Some domains have no crisp oracle; bound claims and require expert/unknown outcomes |
| R13 · P0 | A multimodal judge answers from text and ignores missing/wrong pixels or waveform | Artifact replacement/masking, negative questions and actual-evidence tests; qualify visual/audio dependence per slice | Strong aggregate agreement can still miss rare domain failures |
| R14 · P0 | A video/audio critical event occurs between sampled times, or a crop/resample invalidates labels | Event-aware bounded inspection, timing/region transforms and dependency revalidation; test brief events/offsets | Complete review of long complex media can be expensive or infeasible under the cap |
| R15 · P0 | Seven-number robot actions are normalized using the wrong frame/unit/meaning | Authoritative conventions, independent transform checks and embodiment-specific scope; test shape-compatible wrong conventions | No offline validation grants real-robot safety or unseen-embodiment transfer |
| R16 · P0 | A novel synthetic row still leaks a private person's sensitive attributes | Explicit attacker model/rights; empirical leakage probes where authorized; separate formal privacy mechanism/accounting for a DP claim | Synthetic is not inherently anonymous; some privacy/utility requirements are incompatible |
| R17 · P0 | A latest-value table, amended filing or normalization step leaks future information into a historical task | Point-in-time source/feature/transform lineage and availability filters; test amended data and future statistics | Historical availability may be unrecoverable; hold rather than fill with present knowledge |
| R18 · P0 | A client-supplied verifier passes every output or encodes inaccessible proprietary assumptions | Treat verifier as untrusted evidence, audit against invalid/alternative controls, version it and separate release authority | Client preference cannot establish scientific correctness |
| R19 · P1 | A huge project plan forces all source needs into every row, exhausting context or hiding relevant exceptions | Scenario-specific need subsets, row-wide token/media budgets and corpus-level coverage; test many-needs and exception cases | Dependency discovery can miss a needed fact; post-generation support checking remains necessary |
| R20 · P1 | A polished generated answer adds an unsupported material claim outside the retrieval plan | Claim/obligation extraction and sufficiency checks after generation; hold/repair or scoped research | Claim extraction itself must be calibrated; omitted claims can escape a weak checker |
| R21 · P1 | Near-duplicate paraphrases or adjacent clips inflate counts and leak across splits | Lineage-aware grouping plus qualified semantic/perceptual dedup; test transformed/translated derivatives | Perfect semantic dedup is not guaranteed; report method coverage and misses |
| R22 · P1 | Removing every difficult row produces a higher average score and a worse dataset | Coverage/difficulty/utility controls, baseline/no-op, unchanged slices and fresh intervention evaluation | Customer utility may be uncertain; do not optimize only a filter's score |
| R23 · P1 | Prompt optimization repeatedly evaluates the final set, or adaptive peeking creates a false winner | Protected fresh groups, experiment ledger, predeclared analysis and valid sequential/fixed checkpoints | Unanticipated selection can require a new qualification sample |
| R24 · P1 | A risk-enriched diagnosis sample is reported as a whole-dataset defect rate | Separate probability audit, inclusion probabilities/group/stratum/unknown handling and uncertainty | Small rare slices may remain underpowered |
| R25 · P1 | Generator and judge share a systematic misconception and agree confidently | External references/deterministic checks, diverse calibrated error probes and domain adjudication | Expert/reference error remains possible; preserve contestability and provenance |
| R26 · P1 | Complex synthetic tables match marginals but break joins, tails or temporal dependencies | Contract-specific relational/joint/conditional/time/query checks with real holdouts where permitted | General LM synthesis may not satisfy the required distribution; suitable external routes can be absent |
| R27 · P1 | Difficult synthetic cases contain recognizable artifacts that make the target trivial | Nuisance/label dependence probes, natural hard errors, source/scene/group holdouts and realistic consumer input | Broad real-world generalization cannot be established by a small synthetic benchmark |
| R28 · P1 | Many agents/alternatives appear better only because they spend far more on generation and judging | Matched quality constraints, full cost/exposure accounting and cost-per-qualified yield; predeclared budgets | Cost/latency and provider prices can drift; no current unit economics claimed |
| R29 · P1 | A custom extension or learned summary transfers private strategy across clients | Explicit reuse/IP/purpose review, clean generic artifacts and independent evaluations; no cross-project corpus | A summary can disclose proprietary criteria even without direct quotes |
| R30 · P1 | Standard customers are shown generic demos, cherry-picked previews or unavailable families | Capability/status cards, representative intended-recipe previews, visible unknowns/limits and honest stage counters | Trust also needs actual delivery/support experience, not documentation alone |

## 2. Current code gaps this design must not hide

The inspected repository currently has one authored text-generation fixture; it is not a general task-solving engine. Its executable path explicitly restricts the family and observed provider/model. Production composition fails closed. The seven family names in contracts/UI and authored skill templates do not establish seven functioning scientific harnesses.

The current `Row` input/target representation is text-oriented. It lacks the proposed typed temporal/spatial/media/action relations. There is no qualified family/plugin registry, runtime-skill loader, automated task constructor, controlled research allocator or calibrated semantic evaluator bundle.

Context preparation is real local mechanics: source versions, bounded text/Markdown artifacts, reviews, snapshots, lexical retrieval, separate fixture search scope and workflow bindings. It does not yet provide semantic relevance/entailment, domain authority validation, original-web-document acquisition, robust multi-format parsing, automatic safe row-gap research or actual token accounting.

The worker currently queries from broad intended-input/coverage text and applies all plan needs. The proposed scenario-specific construction/subset/dependency model is not already implemented. Matching words or reviewed source eligibility cannot prove a row's factual support.

The native OpenAI adapter is contract-tested with injected Responses-shaped data and not connected for live calls. Monetary caps/provider reconciliation and qualified route/model metadata are not established by fixture search units. Real Firebase membership/invitation, R2 access/lifecycle, Cloud Tasks dispatch, hosted callbacks, load/restore/deletion and sandbox evidence remain separate work.

Prior saved results (79 local and seven disposable PostgreSQL tests) concern the earlier engineering increment. No tests or benchmarks are newly passed by this manual design review. No live output, actual comparative quality, privacy guarantee, legal/financial accuracy, physical validity or downstream learning gain is established.

## 3. Corrections applied while reviewing the proposal

- Added an explicit distinction between project-wide evidence coverage and per-scenario required needs, with post-generation obligations for newly introduced claims. This prevents "top-k for all project needs" becoming an accidental universal rule.
- Kept generated research notes distinct from original sources and required temporal/authority checks; a successful search cannot close every factual gap.
- Made observed, authored, generated and derived evidence classes explicit across media and recorded robotics. Edit masks, scripts, task intent and source conventions are not treated as automatically true observed labels.
- Kept formal privacy, downstream utility, physical validity and task correctness separate. Strong claims need their own evidence or remain unsupported.
- Required evaluator/oracle audits, natural hard failures and a disagreement/unknown path instead of relying on a universal judge or larger panel.
- Preserved existing mandatory production checkpoints and current conservative context invalidation. Supplemental audit/evolution alternatives are proposals for review, not silently relaxed controls.
- Separated design-ready, experiment-ready, capability-ready and commercial-ready gates. Coding can implement a reviewed scientific design; literature alone cannot pre-certify the resulting system.

These corrections are documentation-level design refinements. No operational boundary or application code was changed.

## 4. Remaining limits and review disposition

**Recommended next internal gate:** founder review of the shared architecture, authored cases, evaluation philosophy and explicit capability boundaries, followed by scoped contract/fixture implementation. **Hold:** live experiments, private-data use, cloud mutation, broad availability claims and production until their separate requirements are satisfied.

Research literature and careful design reduce avoidable blind spots; they do not eliminate uncertainty or guarantee every complex problem is solvable within API-only constraints, budget, available sources and reliable evaluators. The useful outcome is a strong supported envelope, a measurable path to enlarge it and honest handling of unsupported requests.

Before any claimed capability is released, each relevant R01–R30 scenario needs an implemented control and actual test/evidence disposition. Some apply to the whole platform; others apply only to a family/composition. Unresolved P0 boundaries block the affected capability. Accepted residual risks must have an owner, rationale, limited scope and revisit trigger; they cannot waive permissions or mandatory correctness gates.
