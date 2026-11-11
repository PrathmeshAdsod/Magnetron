# Advanced acceptance casebook

**All 32 full cases and seven traces were authored proposals, not commercially qualified results.** Subsequent local implementation now exercises four explicitly bounded, partial task contracts per family; see [current scope and evidence](../../SEMANTIC_WORKFLOW_READINESS.md). This does not establish that these full workloads or bespoke compositions are solved. Organizations, inputs, requested quantities and error injections remain hypothetical, and named datasets grant no usage permission.

The goal is an advanced standard product with an explicit support envelope, plus custom research/extensions where the envelope must grow. Every case inherits WORKFLOW.md permissions, project isolation, held-out separation, cost limits and release gates. A case can be useful for qualification without becoming a supported customer capability immediately.

## Language & Reasoning

Common harness requirement: construct realistic tasks and legitimate inputs, preserve answerability and scope, produce grounded/checked targets, and evaluate individual claims and dataset distribution. Sources S01, S08–S11 motivate separable checks; these fictional cases are not benchmark reproductions.

### L1 — Time-sensitive, multi-jurisdiction policy interpretation

- **Customer outcome:** a dataset for answering complex policy questions across two jurisdictions, several amendments and contract-specific exceptions, with explicit clarification/abstention cases.
- **Permitted inputs:** reviewed original editions, effective/available dates, expert applicability annotations and authorized private clauses. The eventual learner receives the same declared document access; no hidden legal source is assumed.
- **Construction:** create fact patterns varying event date, actor, jurisdiction, exception and missing facts. Build an obligation matrix before target generation; retrieve both applicable rule and exception, distinguish source conflict from ambiguity in the user's facts.
- **Target/evidence:** qualified interpretation or a precise missing-information request; exact source edition/spans and a concise rationale. Hypothetical legal rules require a domain expert; no real legal determination is made here.
- **Evaluation:** obligation-level support, authority/temporal applicability, exception coverage, calibrated expert judgment and false confident-answer rate on unanswerable cases.
- **Blind spot / hold:** a newly published summary can describe a future rule. Retrieval similarity and a real citation may both pass while the conclusion is inapplicable. Hold on unverified edition, unresolved conflict or missing essential facts; do not ask a model to vote away legal uncertainty.

### L2 — Multi-filing financial reconciliation with amendments

- **Customer outcome:** evidence-grounded question/answer and structured calculation records combining narrative disclosures, tables and amended filings.
- **Permitted inputs:** versioned public filings and authorized notes, units, taxonomy, entity and reporting-period identifiers; publication/availability cutoffs. An SEC connector is only a candidate source (S33), not a currently connected service.
- **Construction:** vary consolidated versus segment values, duration versus instant facts, units, fiscal calendars, amended versus original values and genuinely absent disclosures. Generate questions from the intended analysis, not solely convenient facts already extracted.
- **Target/evidence:** source-linked figures, deterministic calculation trace and answer/unknown status. Preserve source disagreement rather than averaging numbers from different concepts.
- **Evaluation:** exact numeric/units/period checks, table-cell and narrative provenance, calculation replay and expert validation of accounting semantics.
- **Blind spot / hold:** arithmetic can be perfect on mismatched periods. Public availability does not guarantee an aggregate API preserves the requested historical edition. Hold when point-in-time provenance or concept mapping is uncertain. No investment/trading advice is produced.

### L3 — Checkable combinatorial reasoning and infeasibility

- **Customer outcome:** demanding scheduling/allocation reasoning records with interacting constraints, plus impossible and underspecified variants.
- **Permitted inputs:** fictional resources, time windows, precedence, capacities and objective definition. All necessary facts are observable; latent authoring state is evaluator-only.
- **Construction:** use reviewed constraint representations to generate feasible tasks with witnesses and infeasible tasks with checkable conflicts; vary constraint interactions, slack and equivalent valid solutions. Compare solver-derived targets with independently generated alternatives where appropriate.
- **Target/evidence:** a valid solution and concise verification, or a justified infeasibility/clarification outcome. Do not demand a single wording or one arbitrary optimum among equivalent solutions.
- **Evaluation:** deterministic feasibility/objective checker, independent small-instance checks, specification/checker consistency, semantic constraints not expressible in the checker and distribution of difficulty.
- **Blind spot / hold:** a bug in the authoring solver can manufacture both task and "gold" answer. Hold if independent validation disagrees or the objective is ambiguous. Constraint-checking code still needs review and isolation; a long rationale is not proof.

### L4 — Repairing a difficult multilingual domain dataset

- **Customer outcome:** improve an existing corpus with mistranslated exceptions, outdated references, contradictory labels and sparse hard cases while preserving its intended task.
- **Permitted inputs:** immutable source checkpoint, licensed multilingual references, language-specific terminology and protected group/split map. Diagnose permitted development records only.
- **Construction:** combine whole-corpus structural profiling with representative and defect-enriched diagnosis; use a separate probability audit for population estimates. Compare no-op, deterministic normalization, targeted label repair and coverage additions.
- **Target/evidence:** explicit row/dataset interventions with before/after spans, language-specific reasons, source editions and unchanged-control evidence; original and child checkpoints retained.
- **Evaluation:** bilingual expert agreement, preserved negation/entities/units, coverage and subgroup regression, independent sampling and fresh groups outside diagnosis.
- **Blind spot / hold:** fluency can improve while meaning reverses, and deleting every hard record can inflate scores. Hold or quarantine uncertain labels; a 500-row diverse diagnosis cannot certify every unsampled record.

### Worked trace LT — L1 amendment error (hypothetical)

1. A scenario asks about an event before an amendment takes effect. The source plan distinguishes event time, publication time, known availability and effective interval.
2. Retrieval returns an older original rule and a newer summary. A relevance score alone cannot choose between them; the applicability check finds the summary describes a later rule.
3. The candidate answer nevertheless applies the later rule. Claim checking finds a cited sentence that exists, but temporal evaluation fails. The record becomes `contradicted_applicability`, not "cited therefore correct".
4. A bounded repair can regenerate from the eligible edition only if the evaluation/repair scope is qualified. An unresolved interpretation goes to expert adjudication and remains unqualified.
5. An expert changes the applicability annotation for an entire exception category. That is a material evaluator/domain-pack change: create a new version, repeat affected/fresh controls and renew preview/approval before production.
6. The release evidence must show actual per-slice qualified counts, held cases, source editions and limits. This trace is a design walk-through, not a measured successful repair.

## Agents & Computer Use, including coding

Common harness requirement: observations, tool schemas, actions, state, goals and forbidden side effects form the record. Synthetic action sequences need execution/replay evidence under a qualified sandbox to be labelled execution-verified. S02–S04 motivate task/verifier audits and episode-level reliability. No customer account is operated by these proposals.

### A1 — Multi-file transactional bug and recovery task

- **Customer outcome:** repository-level coding tasks covering a concurrency/retry defect across API, worker and persistence layers, with alternative valid patches.
- **Permitted inputs:** an authorized repository snapshot, issue/specification, dependency lock and realistic development documentation. Hidden tests/reference fixes stay outside agent access and network scope.
- **Construction:** create or select task variants with independently verified failure witnesses, state/retry invariants and solvability checks. Avoid copying the reference patch into the issue or leaking it through git history, fixtures, logs or upstream access.
- **Target/evidence:** patch, reproducible execution receipt and concise rationale; test/environment identities and observed outcomes. A narrated patch without execution has a lower evidence class.
- **Evaluation:** clean grading environment, independent behavior/security/regression tests, no credit for edited graders, resource limits and multiple runs where concurrency is stochastic.
- **Blind spot / hold:** a patch can pass by weakening tests, skipping a state transition or depending on a contaminated environment. Hold until the isolated execution boundary and task/verifier consistency are qualified. Cloud Run Jobs alone is not proof of sandbox safety.

### A2 — Stateful tools, exceptions and partial failure

- **Customer outcome:** training/evaluation trajectories for a tool-using assistant that follows company policy while responding to contradictory user facts, delayed API results and repeated requests.
- **Permitted inputs:** fictional policy, typed tool schemas, local task state and explicit consent/action limits. No live banking, CRM or payment integration is necessary for dataset research.
- **Construction:** vary hidden-but-recoverable state, uncertainty, authorization, failure timing, duplicate requests and policy exceptions. Make the task resolvable from allowed observations; include cases that require clarification or decline.
- **Target/evidence:** observations/actions with time/order, permitted state changes, partial failures and final outcome/hold. Distinguish a valid tool call from successful business completion.
- **Evaluation:** terminal and intermediate state invariants, forbidden action detection, schema arguments, retry semantics and repeated-episode reliability; a dialogue judge supplements state checks.
- **Blind spot / hold:** a correct final state can conceal an unauthorized intermediate action. Hold on missing execution evidence or policy conflict. This is evaluation data for customer-owned agents, not Magnetron operating their business workflow.

### A3 — Long computer-use task with asynchronous state

- **Customer outcome:** grounded GUI trajectories for an authorized replica containing multi-step forms, asynchronous validation and changing information across screens.
- **Permitted inputs:** controlled replica UI, task artifacts, accessibility/screenshot observations and explicit workflow policy. No real customer credentials or production mutations.
- **Construction:** vary layout, locale, stale fields, delayed validation and newly arriving facts. Define legal checkpoints, recoverable states and the information the learner can actually observe.
- **Target/evidence:** timestamped observations/actions, verification states and evidence of permitted completion or a safe handoff.
- **Evaluation:** actual application state plus intermediate policy checks; observation/action grounding and held-out UI variants. Evaluation cannot rely on an agent saying "done" or matching a final screenshot alone.
- **Blind spot / hold:** a visually similar button may execute a different action; accessibility and pixels can disagree. Pause at authority boundaries or irrecoverable uncertainty. Replica behavior and rollout consistency need qualification before the trajectory is a verified training example.

### A4 — Proprietary API migration across languages

- **Customer outcome:** complex code migration tasks covering API semantics, cancellation, pagination and failure behavior across two language clients.
- **Permitted inputs:** authorized versioned SDK/repository snapshots, migration documents, behavior contracts and private test fixtures. Source access is project-scoped and licensing/IP terms are recorded.
- **Construction:** derive semantically meaningful migration variants, dependency cases and negative paths; vary language structure and surrounding application patterns without leaking expected patch tokens.
- **Target/evidence:** equivalent valid migrations with typed API/state assertions, clean test receipts and explicit unsupported cases.
- **Evaluation:** per-language compile/test checks, cross-language semantic equivalence, backward-compatibility obligations, adversarial failures and independent task review.
- **Blind spot / hold:** tests may encode incidental formatting, or generated fixes may simply reproduce private reference code. Clarify redistribution/derived-data rights, audit task independence and hold where external execution or package access is unapproved. New proprietary verifiers belong to scoped custom work.

### Worked trace AT — A1 verifier defect (hypothetical)

1. A task specification promises cancellation is safe after an acknowledged state transition. Candidate and reference patches both pass the obvious success test.
2. A clean adversarial run reveals a duplicate notification. The candidate fails a valid state invariant and is not accepted because its normal tests passed.
3. A second candidate follows the specification but fails a hidden test requiring an undocumented field name. This is classified as a potential task/verifier defect, not immediately a model error.
4. An independent reviewer adjudicates the specification/test mismatch. The task or verifier receives a new version; prior rankings dependent on it are invalidated and rerun on eligible groups.
5. Test-related modifications are excluded from candidate grading and reference solutions are inaccessible. Re-grading uses only the admitted patch in a clean reviewed environment.
6. No trajectory gets execution-verified status until both runtime isolation and grading evidence exist. No benchmark or code was run while authoring this trace.

## Images, including image–text

Common harness requirement: typed image artifacts, grounding/annotation obligations and independent visual checks. S14–S17 motivate atomic obligations and testing the evaluator's visual dependence. No model weights are hosted or image API called here.

### I1 — Dense compositional scene with relations and counts

- **Customer outcome:** image–text training pairs where multiple similar objects have exact attributes and relative positions, including hard negatives and ambiguity-aware questions.
- **Permitted inputs:** authored scene specifications and permitted visual references. The task states which properties must be visible and at what granularity; invisible/occluded obligations cannot be assumed true.
- **Construction:** vary counts, attribute bindings, spatial relationships, distractors, viewpoints and style independently. Compare direct text generation with a structured scene specification under matched scope.
- **Target/evidence:** image, atomic scene obligations, verified regions/relations and image-grounded questions whose answers follow from visible pixels.
- **Evaluation:** independent detector/region checks where calibrated, visual-question controls, count/relation human adjudication, style/domain sensitivity and perceptual diversity.
- **Blind spot / hold:** a VQA model may answer from the prompt or an object detector may miss an object. Replacing the image with an unrelated one must break the score. Unresolved visibility, counting or relation failures block qualification rather than being averaged into aesthetics.

### I2 — Document/chart image with exact semantic fields

- **Customer outcome:** difficult document-understanding examples containing multi-column layouts, footnotes, tables, charts, low contrast and relevant missing fields.
- **Permitted inputs:** licensed templates or authorized originals, known layout/data source and fonts/assets with permitted use. Generated fictitious documents are explicitly marked synthetic in provenance.
- **Construction:** produce layout and underlying structured data together; vary formatting, language, crop/noise and table/footnote relationships while preserving the intended difficulty. Do not embed hidden answer text unavailable to the visual consumer.
- **Target/evidence:** document image plus field/table/chart targets linked to regions and the underlying authored values, including unreadable/absent labels.
- **Evaluation:** render/parse integrity, field-to-region correctness, visual legibility, units/negation, chart/data agreement and independently annotated hard samples.
- **Blind spot / hold:** text can be correct in hidden structure but illegible or absent in rendered pixels. A renderer's source file is insufficient visual evidence. Hold unreadable mandatory fields or revise the contract to include genuine abstention cases.

### I3 — Controlled industrial-defect edits and annotations

- **Customer outcome:** improve rare-defect coverage for visual inspection while preserving component identity, geometry and unaffected regions.
- **Permitted inputs:** authorized original components, expert defect definitions and masks/regions where change is allowed. Proprietary CAD/product assets remain private to the project.
- **Construction:** create bounded defect variants through an eligible edit route; vary lighting/material/viewpoint independently from the target defect and retain clean controls. Keep edit intent separate from actual observed defect evidence.
- **Target/evidence:** edited image, parent hash, transformation scope, reviewed defect class and verified annotation. An edit mask is an instruction, not an automatic true segmentation label.
- **Evaluation:** unchanged-region checks, component identity/geometry, actual defect visibility/boundary, expert realism and hard negative discrimination on held-out component families.
- **Blind spot / hold:** the model can change an unrelated edge or produce a convincing reflection rather than a defect. Quarantine uncertain labels; do not claim real-world detection improvement without a separately valid downstream study.

### I4 — Multi-view product consistency with difficult variants

- **Customer outcome:** image sets with consistent product attributes across views, crops and contextual placements, with task-specific image/text labels.
- **Permitted inputs:** owner-authorized product views and immutable brand/component invariants. No invented customer brand, certification or physical property.
- **Construction:** vary only approved axes and record a shared entity specification; qualify each view and pairwise consistency. Preserve difficult materials/text and include ambiguous views where an attribute is genuinely not observable.
- **Target/evidence:** grouped views with entity/attribute annotations and source lineage; answers may identify insufficient view evidence.
- **Evaluation:** observable identity/details, OCR where appropriate, view consistency, unchanged brand properties, perceptual repetition and independent visual review.
- **Blind spot / hold:** independently plausible images can depict different products. Passing individual image checks does not qualify the set. Limit the supported transformation/view envelope to evidence and route capability; new precision requirements may require custom research.

### Worked trace IT — I3 false defect label (hypothetical)

1. The source permits editing one region of a component to add a specified surface defect; unrelated geometry and markings must remain unchanged.
2. The provider returns an image with a bright streak in that region and a changed edge elsewhere. Its execution receipt proves a call, not defect realism or invariant preservation.
3. Region comparison flags the edge change. A general visual judge calls the streak a defect, while an expert/different qualified inspection path identifies a lighting reflection. The disagreement stays visible.
4. The candidate is quarantined. Its requested edit mask is not exported as ground-truth defect segmentation. A repair is attempted only if its scope/cost is admitted and the repair policy is qualified.
5. Fresh qualification uses different component groups and natural confusing reflections, not only easy injected errors. If boundary verification remains unreliable, the segmentation capability is held rather than silently converted to classification.
6. Delivered evidence, if later qualified, distinguishes synthetic appearance, annotation evidence and unmeasured downstream utility. No image was generated for this trace.

## Video and supported multimodal combinations

Common harness requirement: actual decoded time, entity identity, events and modality alignment. S18–S19 motivate distinct quality dimensions and evaluator limitations. Generated clips may be visually credible without representing physically validated events. Media duration/resolution/conditioning limits must be qualified per route.

### V1 — Ordered industrial events with brief violations

- **Customer outcome:** video/event datasets for recognizing a complex approved procedure, including wrong-order, missing-step and ambiguous variants.
- **Permitted inputs:** authorized procedure definitions, licensed assets or recordings and expert event definitions. Synthetic clips are labelled synthetic; procedure context does not certify safe real-world behavior.
- **Construction:** define events/participants/temporal relations first, then compare eligible generative approaches or annotate permitted recorded clips. Vary context, duration and distractors without making the label obvious from superficial visual cues.
- **Target/evidence:** clip, event intervals, observed order, compliance/unknown label and frame-linked evidence. Generated intention is not the ground-truth event sequence.
- **Evaluation:** event visibility, temporal boundaries, mandatory/prohibited order, short-event detection, held-out settings and expert adjudication. Include full relevant temporal windows rather than only sparse representative frames.
- **Blind spot / hold:** a brief violation can fall between sampled frames; an impressive clip may omit the decisive event. Hold unsupported procedure claims or unobservable mandatory actions. No real operational safety decision is delegated to Magnetron.

### V2 — Identity and counts through occlusion and re-entry

- **Customer outcome:** tracking and temporal QA records involving several similar objects, occlusion, camera motion and re-entry, with realistic uncertainty.
- **Permitted inputs:** reviewed scene/entity constraints or authorized original recordings. Ground-truth identity must come from enough evidence, not the narrative prompt alone.
- **Construction:** vary occlusion duration, object similarity, scene cuts, viewpoint and evidence availability; include both recoverable and fundamentally ambiguous identity cases. Qualify recorded-derived and generated paths separately.
- **Target/evidence:** track/entity IDs where supported, temporal regions and explicit ambiguous intervals; distinguish visible count, total known count and inferred identity.
- **Evaluation:** identity switches, count/track consistency, boundary accuracy, visual evidence and blinded adjudication of ambiguity.
- **Blind spot / hold:** a tracker can smoothly follow the wrong identical object; a VLM may use prior narrative expectations. When identity cannot be recovered, produce a qualified uncertainty label rather than a fictional continuous track. Some generative requests may remain unsupported.

### V3 — Long procedure understanding from authorized recordings

- **Customer outcome:** grounded instructional QA, step segmentation and inconsistency examples derived from complex multi-step recorded procedures.
- **Permitted inputs:** original recordings, transcript/audio, diagrams and procedure manual, each with rights and alignment. No action is assumed visible simply because narration or a manual describes it.
- **Construction:** build questions requiring information across steps, deliberate missing-evidence variants and cross-modal conflicts; group all adjacent clips and derivatives from one recording together for splits.
- **Target/evidence:** video intervals and text/diagram references supporting an answer, conflicting observations or a precise clarification request.
- **Evaluation:** time-localization, cross-source support, scene/event completeness, modality-specific contradiction and long-context answerability; review systematic omissions by step type.
- **Blind spot / hold:** a narrator can state the intended step while the visible action differs. Evaluate audio and pixels independently before their alignment. Masked instructions, hidden labels or future frames cannot leak into learner inputs for a prefix task.

### V4 — Multi-shot event continuity with image/audio conditions

- **Customer outcome:** advanced multimodal datasets where an entity, object state and event chronology remain consistent across a multi-shot sequence and any required soundtrack/captions.
- **Permitted inputs:** licensed identity references, event plan and permitted voice/audio sources; maximum duration, shot boundaries and required conditioning are explicit.
- **Construction:** maintain a shared entity/state timeline across eligible external jobs, distinguish native generation from stitched/transformed output and qualify each transformation. Do not infer long-video support from a short-clip API.
- **Target/evidence:** final decoded media, shot/state/interval annotations, parentage and cross-modal alignment. Each claimed event must be actually observable.
- **Evaluation:** within- and cross-shot identity, state continuity, event order, audio/video timing, captions and whole-sequence review in addition to clip checks.
- **Blind spot / hold:** separately correct clips can form an impossible sequence. If duration, identity precision or verification exceeds the qualified envelope, return conditional research/unsupported status rather than presenting a stitched prototype as a solved capability.

### Worked trace VT — V2 ambiguous identity (hypothetical)

1. Two visually identical objects cross behind an occluder. The task author intends object A to reappear on the right, but the actual frames do not distinguish the two identities.
2. A tracker produces confident continuous IDs. A clip-level semantic judge agrees with the authored description; neither observation establishes identity.
3. The evaluator checks the evidential basis for the hidden interval and finds genuine ambiguity. The authoring intention is moved to evaluator-only metadata, not exported as an observed target.
4. The record can qualify as an uncertainty/ambiguous-tracking example if that class is in the approved task. It cannot qualify as an exact-ID example. Changing the class/distribution after preview requires scoped review.
5. If the customer requires exact identity, request sufficient recorded/marker evidence or regenerate within approved constraints. Regeneration is a new billable attempt, not an unlimited retry.
6. Fresh tests use different scenes/occluders/camera patterns and check that the evaluator does not merely favor smooth tracks. This trace provides no video or physical-world success evidence.

## Audio & Speech

Common harness requirement: waveform/time/channel/speaker representation; content and perceptual checks appropriate to the task. S20–S22 motivate language/task slices and controlled listening. Transcription agreement alone cannot establish synthesis quality, correct attribution or intended meaning.

### U1 — Code-switching speech with critical entities and numbers

- **Customer outcome:** multilingual recognition/understanding data with code-switching, accents, negation, names, quantities and domain-specific terms.
- **Permitted inputs:** consented or licensed voices/recordings, terminology/pronunciation references and task-specific normalization policy. Speaker attributes come only from authorized labels, not inferred sensitive traits.
- **Construction:** vary language transitions, speaking rate, background conditions and critical entities without changing intended semantics; retain raw spoken forms and normalized targets separately.
- **Target/evidence:** audio and aligned transcript/translation/entity slots, language spans and uncertainty. The learner receives only the modalities its intended use permits.
- **Evaluation:** language-appropriate token/character error measures, critical entity/number/negation correctness, alignment and native-speaker review on hard slices.
- **Blind spot / hold:** low average word error can hide a wrong amount or inverted negation; an ASR judge may share the generator's pronunciation bias. Critical semantic errors fail their own gate. Uncertain audio should not be confidently relabelled from a script that is not audible.

### U2 — Overlapping meeting/call transcription and attribution

- **Customer outcome:** long-form diarization, event/decision extraction and speaker-attributed summaries under crosstalk, noise and partial evidence.
- **Permitted inputs:** authorized multichannel recordings, consent/purpose metadata and any genuinely available reference channel or speaker annotation. No unsupported identification of real people from voice.
- **Construction:** create or select complex turn overlaps, interruptions, corrections and ambiguous attributions; qualify composed/generated versus natural recorded audio separately. All session derivatives share split identity.
- **Target/evidence:** interval transcript, speaker IDs/uncertainty and source-linked decisions/commitments. An inferred summary cannot create a commitment absent from the audio.
- **Evaluation:** diarization/overlap measures with declared tolerance, transcription and critical slots, attribution errors, long-context consistency and bilingual/acoustic adjudication where required.
- **Blind spot / hold:** an evaluator may understand the words but assign them to the wrong speaker. When evidence does not identify the speaker, retain ambiguity; do not force a crisp label to improve completeness statistics.

### U3 — Layered acoustic events with audibility constraints

- **Customer outcome:** environmental-audio datasets for overlapping events, event timing and difficult false positives, such as a faint alarm mixed with machinery and speech.
- **Permitted inputs:** licensed stems/recordings and permitted transformations, with source/consent constraints. A synthetic mixture does not become a recording of a real incident.
- **Construction:** use bounded, reviewed waveform mixing/transforms or eligible external generation; vary level, overlap, environment and nuisance factors independently. Preserve clean controls and known waveform timing without assuming perceptual audibility.
- **Target/evidence:** mixture, stem/transform provenance, event intervals and audible/uncertain labels; no invented causal claim about the physical source scene.
- **Evaluation:** decode/clipping/channel checks, event onset/offset accuracy, independent event detection and calibrated listener audibility under declared playback conditions.
- **Blind spot / hold:** a stem present mathematically can be inaudible in the final waveform. An event label needs perceptual evidence appropriate to the task. Reject/mark ambiguous masked events instead of treating the mix recipe as a complete audio oracle.

### U4 — Controlled speech synthesis with exact meaning and prosody

- **Customer outcome:** high-quality speech/text pairs preserving exact domain entities, numbers and negation while controlling phrasing, pace, emphasis and multilingual pronunciation.
- **Permitted inputs:** licensed synthetic/consented speaker routes and pronunciation/lexicon references. No unapproved voice cloning or private voice transmission.
- **Construction:** define semantic slots and prosodic obligations, synthesize through qualified external routes and inspect the final waveform. Vary style without adding/changing claims or encoding labels through one repeated voice/style.
- **Target/evidence:** waveform, actual transcript/alignment, speaker-use provenance and approved style annotations; the requested script is not automatically the spoken transcript.
- **Evaluation:** critical slots, pronunciation/meaning, listening quality, voice consistency and fairness across the contracted language/speaker slices. Listener study controls are explicit; no ITU compliance claim follows from citing P.808.
- **Blind spot / hold:** an automated MOS predictor or ASR round trip can miss unnatural emphasis, a wrong name or lost negation. Calibrate on real hard failures and use expert listeners for disputed critical content; otherwise hold the capability/slice.

### Worked trace UT — U2 false commitment attribution (hypothetical)

1. Two speakers overlap on a deadline discussion. A transcript candidate captures the date but attributes assent to the other participant.
2. Word-level accuracy looks acceptable; a summary model then invents a clear commitment by the wrongly labelled speaker. Fluency and transcript similarity conceal the substantive failure.
3. Interval/channel review establishes the date but cannot reliably attribute the assent. Separate content correctness, speaker attribution and decision evidence; the latter two remain unknown.
4. If the task permits uncertain attribution, retain an explicit unknown speaker/commitment label and evidence interval. If named commitments are mandatory, hold the record or obtain authorized additional evidence.
5. A repair cannot relabel the speaker solely because the text sounds more plausible. Repeat affected checks on corrected waveform/annotation versions and untouched session controls.
6. Fresh qualification separates sessions/speakers and tests whether the evaluator treats loudness or accent as evidence of authority. No audio processing or listening study was performed for this trace.

## Tables & Time Series

Common harness requirement: distinguish constraint-valid test data from statistically representative synthetic data, and both from evidence of downstream utility or formal privacy. S23–S24 motivate multiple evaluation dimensions; S27 limits privacy claims. External inference remains the rule: locally training/serving a tabular generator is not silently introduced.

### T1 — Relational order, inventory and accounting records

- **Customer outcome:** advanced multi-table test datasets with foreign keys, temporal order, inventory conservation, refunds, partial shipments, currencies and exceptional states.
- **Permitted inputs:** authorized schemas/business rules and permitted summaries or examples. The contract distinguishes fictional constraint-valid testing from matching a real production distribution.
- **Construction:** plan entity/state histories, then derive consistent tables using reviewed deterministic constraints and eligible external proposals. Vary relationship cardinality and hard state interactions; retain intentionally invalid cases with explicit expected failure labels.
- **Target/evidence:** versioned relational artifacts, schema/key/units metadata and expected query/state outcomes; lineage ties every derived row to its scenario.
- **Evaluation:** referential/uniqueness checks, conservation equations, allowed state transitions, temporal invariants, query-based utility and corpus-level coverage of exceptional cases.
- **Blind spot / hold:** individually plausible rows can form an impossible database. Matching marginal histograms cannot establish valid joins or realistic joint behavior. Hold unverified relationships and clarify whether realism or just contract-valid testing is required.

### T2 — Rare-event data with utility, privacy and subgroup trade-offs

- **Customer outcome:** enrich rare-event coverage in a sensitive tabular corpus while preserving meaningful relationships and limiting leakage from source records.
- **Permitted inputs:** consent/rights-qualified seed data or approved sufficient summaries, permitted feature set and group-based partitions. No private rows reach external inference without scoped approval.
- **Construction:** separate representative synthetic sampling from deliberately enriched challenge cases; record sampling weights/assumptions and preserve distinct purposes. Compare constrained generation and targeted repair under privacy/use eligibility.
- **Target/evidence:** records with provenance, distribution intent, constraints, labels and unknowns; no automatic "anonymous" flag because a row is new.
- **Evaluation:** relational/joint/tail statistics, rare-slice coverage, query/task utility, duplicate/near-neighbor and attack-oriented leakage studies where authorized, and subgroup regressions. Empirical tests and formal privacy guarantees are reported separately.
- **Blind spot / hold:** a plausible unique row can still reveal membership or sensitive attributes. Sparsity can make both realistic synthesis and safe release unattainable. If required utility/privacy cannot jointly meet the contract, report infeasibility rather than removing checks or inventing a privacy score.

### T3 — Multivariate telemetry with regimes, faults and missingness

- **Customer outcome:** synthetic/derived time-series data for complex anomaly recognition with interacting sensors, operating regimes, delayed effects and incomplete observations.
- **Permitted inputs:** authorized recorded telemetry, units/calibration, event annotations and permitted process constraints. A labelled root cause needs real evidence or an explicit authored generative mechanism, not a model's confident story.
- **Construction:** model the allowed scenario/event timeline and dependency constraints; vary regimes, fault onset, noise, sampling and missingness. Qualify authored perturbations separately from statistical-resemblance claims and hold out source machines/periods.
- **Target/evidence:** aligned series, event intervals, known authored changes, uncertainty and transformation lineage. Differentiate recorded, interpolated and synthetic values.
- **Evaluation:** temporal alignment, autocorrelation/cross-sensor/seasonal/tail behavior, constraint validity, anomaly timing and generalization to untouched machines/regimes. No one proxy predictor is the full quality metric.
- **Blind spot / hold:** a series can have correct univariate distributions but impossible lag relationships. A forecasting probe may exploit synthetic artifacts. Hold unsupported causal labels, unqualified external routes or extrapolation beyond validated regimes.

### T4 — Point-in-time financial/event data with revisions

- **Customer outcome:** evaluation/training datasets linking historical public disclosures and licensed market/event data, with availability-aware features and explicitly defined future outcome labels.
- **Permitted inputs:** versioned original filings/events, access terms, timestamps/time zones, units, corporate-action conventions and licensed observations. This is dataset construction, not a trading strategy or live execution service.
- **Construction:** define each row's decision cutoff and outcome horizon. Join only facts available by the cutoff; treat later amendments/restatements as separate future knowledge. Split chronologically and by entity/source as the contract requires; fit transforms on eligible training data only.
- **Target/evidence:** source-linked historical features, explicit outcome labels in the target channel and knowledge/observation/effective-time lineage. Future targets never enter learner inputs or retrieval.
- **Evaluation:** point-in-time replay, availability and calendar/units checks, entity survivorship/revision audits, leakage probes and held-out periods/regimes. Document missing historical evidence.
- **Blind spot / hold:** a latest-value API or revised label can leak future knowledge into an apparently historical row. Hold unverifiable cutoffs or prohibited source use. A web-search timestamp cannot certify the historical availability of a fact.

### Worked trace TT — T4 revised fact leakage (hypothetical)

1. A historical row is defined at decision time K. Its source search finds a current disclosure summary containing a later revised figure.
2. The figure is mathematically valid and its citation resolves, but the source-version/availability filter shows it was unknown at K. The row fails point-in-time eligibility before generation.
3. If the original eligible figure is available, use its edition and keep the amendment as a separate linked future event. If not, hold or qualify a missing-information example under the contract.
4. An outcome value after K is permitted only in the target channel for an expressly defined forecast/evaluation task. It is excluded from query construction, exemplars, normalization, corpus statistics supplied to the generator and split selection.
5. Rebuilding affected features creates a child checkpoint and an impact report for dependent rows. Fresh temporal/entity controls test whether the repair merely moved leakage elsewhere.
6. No financial series, investment result, downstream training or real-market evaluation was produced for this trace.

## Robotics & 3D, initially non-simulation

Common harness requirement: explicit embodiment, frames, units, transforms, timing, calibration, observable state and evidence class. S25–S26 motivate heterogeneous recorded-data semantics. Initial support can include static geometry, grounded spatial QA and authorized recorded-episode derivations. Imagined actions are not physically verified trajectories; no robot, simulator or policy-training runtime is introduced.

### R1 — Calibrated 3D scene questions with uncertain visibility

- **Customer outcome:** complex spatial-language datasets using authorized calibrated scans/CAD scenes, involving containment, distances, relative frames and occlusion.
- **Permitted inputs:** reviewed geometry, units, coordinate systems, camera calibration and the modalities actually given to the learner. Hidden geometry cannot make an unanswerable RGB-only question appear fully observed.
- **Construction:** derive spatial relations/measurements from eligible geometry; construct varied questions and ambiguous/visibility-limited cases. Check geometric predicates independently of language paraphrases.
- **Target/evidence:** spatial answers with units/frame and point/region/transform evidence, or an explicit observability limitation.
- **Evaluation:** independent geometry calculations, coordinate/frame validity, visual grounding and expert checks of ambiguous concepts such as "inside" or "reachable".
- **Blind spot / hold:** a correct number in the wrong coordinate frame is wrong. Static geometry cannot establish dynamic reachability, collision safety or robot feasibility. Such claims remain outside this qualified static scope unless separately evidenced.

### R2 — Recorded robot-episode relabelling and canonicalization

- **Customer outcome:** improve authorized offline episodes with consistent language labels, action/frame conventions and reliable alignment across sensors/embodiments.
- **Permitted inputs:** original episode bytes, authoritative action/proprioception definitions, timestamps, calibration and use/derivative rights. Any missing convention is unresolved, not guessed from common dataset names.
- **Construction:** retain original actions/observations; apply only reviewed coordinate/unit/time transformations and evidence-grounded label proposals. Different embodiments remain explicit and are not merged because vector dimensions match.
- **Target/evidence:** derived episodes, transform versions, aligned original refs, supported language labels and unknown/missing states. No unobserved future sensor state is synthesized as a recording.
- **Evaluation:** independent transform round trips, frame/units checks, timestamp alignment, episode boundaries, label/video consistency and source-embodiment holdouts.
- **Blind spot / hold:** action delta versus absolute pose, degrees versus radians, or gripper sign errors can survive schema validation. Hold until conventions are evidenced and expert-adjudicated; this does not establish safe deployment of a robot policy.

### R3 — Static assembly/CAD reasoning with explicit constraints

- **Customer outcome:** advanced 3D assembly relation and geometric-constraint datasets for part matching, orientation and explaining valid/invalid static configurations.
- **Permitted inputs:** licensed CAD/geometry, dimensions/tolerances, task specification and the geometry available to the consumer. Private engineering designs stay within project scope.
- **Construction:** derive controlled static configurations and checkable constraints; vary part families, tolerances and symmetry. Labels distinguish geometry-valid, geometry-invalid and insufficient-evidence cases.
- **Target/evidence:** static geometry/artifacts, constraints, part/frame identities and deterministic measurement witnesses with reviewed tolerances.
- **Evaluation:** geometry/units/part compatibility, symmetry-aware equivalence, independent predicate checks and expert validity of the declared static task.
- **Blind spot / hold:** static fit does not establish material strength, manufacturability, assembly dynamics or safe operation. Do not infer those labels. If CAD parsing/geometric robustness exceeds available validated tooling, the requested slice remains conditional research.

### R4 — Cross-camera spatial grounding and alignment repair

- **Customer outcome:** records connecting a natural-language reference, image regions, depth/point observations and 3D entities across synchronized cameras.
- **Permitted inputs:** calibrated authorized recordings, acquisition times, extrinsics/intrinsics and original annotation confidence. No calibration or identity is assumed from file naming alone.
- **Construction:** derive geometric correspondences and hard negatives; vary view, lighting, similar objects, partial occlusion and timestamp offsets. Preserve episode/scene split identity and label uncertain correspondences.
- **Target/evidence:** cross-view links, image/3D regions, calibration/time-base references and uncertainty with parentage.
- **Evaluation:** reprojection/geometric residuals, semantic identity, temporal synchronization and held-out camera/scene configurations; one low residual cannot prove correct entity identity.
- **Blind spot / hold:** slightly stale calibration or a repeated-looking object can produce plausible but wrong links. Hold disputed correspondences and require authoritative recalibration/evidence rather than "repairing" coordinates to match a desired label.

### Worked trace RT — R2 convention mismatch (hypothetical)

1. Two datasets expose seven-number actions. Their documentation and authoritative artifacts reveal different frame and gripper semantics; shape compatibility does not establish equivalence.
2. A proposed normalizer maps both into one vector format, producing smooth values. A schema/range checker passes it, but a round-trip/orientation check fails on an episode with rotation.
3. The candidate is quarantined and the source convention is marked unresolved. A language model's guess does not establish the transform. Original observations/actions remain immutable.
4. A reviewed correction is versioned, with independent transform fixtures and evidence from the actual embodiment convention. Dependent labels and alignments are re-evaluated, including untouched control episodes.
5. Fresh qualification holds out embodiment/scene groups where possible. The capability card declares exactly which source conventions were checked; it does not claim general cross-robot transfer or physical safety.
6. No robot motion, simulation, local policy inference or training was executed in this trace.

## Bespoke and cross-harness engagements

These four additional cases demonstrate when a standard configuration may become custom research or an extension. Their safety/evidence gates remain the same. See CUSTOM_AND_TRUST.md for ownership and reuse policy.

### C1 — Proprietary financial research and disclosure-review dataset

- **Composition / outcome:** Language + Tables + document images for complex historical disclosure analysis with a client's proprietary taxonomy and bilingual reporting style.
- **Permitted inputs:** public versioned filings plus approved private analyst schema/examples. Public research queries must not disclose private assessment criteria or source contents.
- **Workflow:** map the intended analytical tasks, establish period/concept/units/knowledge-cutoff rules, generate task distributions and compare structured calculations with evidence-grounded narratives. Keep client expert rubrics versioned.
- **Evaluation / acceptance:** financial semantic adjudication, deterministic calculations, original-table/citation support, historical leakage controls, bilingual meaning and blind preference calibration. The customer receives representative difficult previews and transparent holds.
- **Custom boundary:** a private taxonomy may be configuration; a new proprietary scoring/verifier process is scoped research. No automatic adoption of the client's grader as independent truth. This delivers datasets/evidence, not investment decisions or an operated analyst application.
- **Failure / hold:** strong narrative scores can hide a concept or date mismatch. Unresolvable historical provenance, conflicting source rights or expert disagreement blocks affected scope.

### C2 — Industrial multimodal inspection and incident-reasoning corpus

- **Composition / outcome:** Images + Video + Audio + Language for evidence-grounded recognition and explanation of rare visual/acoustic conditions under multiple operating regimes.
- **Permitted inputs:** authorized inspection media, component references, terminology and verified event labels. A generated scene or sound mixture is never recorded incident evidence.
- **Workflow:** define each modality's obligations, construct synchronized task scenarios, compare recorded-derived augmentation with eligible external synthesis, and keep cause, observation and uncertainty separate.
- **Evaluation / acceptance:** visual/event/temporal/audibility checks, cross-modal identity and synchronization, confounder controls and expert adjudication on new components/sites. Customer preferences cannot override missing evidence for a claimed condition.
- **Custom boundary:** a new defect ontology, sensor alignment or proprietary inspection validator can justify custom research. General parsing, rights and version controls should stay reusable platform mechanisms.
- **Failure / hold:** correlated generator artifacts can make a task trivially easy. Report site/machine holdout results and hold unsupported causal or operational-safety claims. Magnetron does not operate plant equipment.

### C3 — Private code migration and tool-policy evaluation suite

- **Composition / outcome:** Agents/coding + Language + structured task-state data using private repositories and a client-specific API/policy specification.
- **Permitted inputs:** explicit repository/derived-data rights, dependency/network scope and separate hidden verification material. No production customer system access is necessary.
- **Workflow:** construct independently solvable task families, pin private versions, qualify a reviewed sandbox, generate patches/trajectories and diagnose task versus candidate failures. Repeated trials and terminal/intermediate invariants complement test passes.
- **Evaluation / acceptance:** clean execution, protected tests, policy invariants, contamination probes and independent human task review. Proprietary test harnesses are tested against intentionally wrong solutions before acceptance.
- **Custom boundary:** a genuinely new private tool protocol or verifier is a reviewed extension; project prompts/schema changes use the standard configuration path.
- **Failure / hold:** task author, generator and grader may share a reference solution or hidden assumptions. Separate access/roles and use fresh repository/task groups. No execution-verified claim without a qualified isolation and grading boundary.

### C4 — Spatial technical-assistance data from private recorded assets

- **Composition / outcome:** Robotics/3D + Images/Video + Language for understanding components and documented actions from calibrated static/recorded evidence.
- **Permitted inputs:** private CAD/manuals, scene/episode records, calibration and intended-use permissions. No live control, simulator access or policy-training product is included.
- **Workflow:** interpret spatial task/observability, derive verified static relationships and recorded event references, then construct realistic learner questions with abstention/ambiguity examples.
- **Evaluation / acceptance:** geometry and frame checks, manual/media alignment, observable evidence, embodiment/scene holdouts and expert annotation review. An action mentioned in the manual is not evidence it occurred in the recording.
- **Custom boundary:** new coordinate conventions, specialized CAD constraints or private labeling processes require scoped extension research. Model routes and specialized endpoints still pass shared eligibility.
- **Failure / hold:** generated or inferred trajectories can be mistaken for measured behavior. Preserve evidence class, refuse physical-safety claims and hold missing calibration. Private spatial data cannot become another project's reusable reference corpus.

## Casebook acceptance use

Before implementing a case, pin the exact capability envelope, available artifacts/rights, independent oracle, unresolved assumptions, evaluator calibration sample, held-out groups, cost ceiling and stopping conditions. Choose fresh task instances during qualification; the public case descriptions themselves are not sealed tests.

For every case, include a competent reference/control, naturally occurring failures, deliberately corrupted examples, valid alternative outputs and genuinely unknown cases. A candidate that meets a benchmark proxy but fails the customer's actual obligations does not qualify. No universal fixed sample count, pass percentage or best model is specified by these authored cases.
