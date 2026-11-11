# Proposed advanced workflow and contracts

Status: design for review. No product code, provider call or migration is implemented by this document. Root decisions and the API-only HLD remain authoritative.

## 1. Work from a capability contract

A project is an order for data and evidence for an intended use. Its contract must describe the learner/consumer, legitimate inputs, target semantics, modality combinations, languages, risk class, source/rights policy, distribution, must-cover slices, exclusions, output formats, evaluation, quantity and budget. A vague instruction such as "make advanced financial data" is not an executable acceptance specification.

Create a capability assessment before accepting production: supported now, conditional research, unsupported or outside initial product scope. Assess the requested combination, not only its individual modalities. Customer approval of an unknown capability does not qualify it. Maintain a support matrix tied to actual route/evaluator evidence; no hidden fallback to a different modality, easier task or cheaper unqualified model.

Task difficulty has dimensions: source hops, interaction horizon, compositional constraints, ambiguity, temporal change, noise/occlusion, rare conditions, representation shifts and verification burden. Specify a realistic distribution of these dimensions, with routine anchors, advanced interactions, hard boundaries and deliberately unanswerable cases. Hard cases alone do not define the buyer's intended workload. Casebook IDs identify proposed acceptance workloads, not a training/test dataset to optimize on indefinitely.

## 2. Shared platform, specialized harness, domain pack, pinned recipe

| Layer | Owns | Cannot do |
|---|---|---|
| Platform | Internal identity, project access, rights/egress, budget reservations, operations, versions, artifacts, audit and release authority | Infer scientific success from a provider receipt or customer approval |
| Family harness | Task/scenario schema, input construction, eligible generation strategies, record/dataset checks, repair/augmentation proposals and export adapters | Change permissions, spend caps, protected data access or release thresholds |
| Domain pack | Reviewed vocabulary, source authorities, temporal/jurisdiction rules, examples, expert rubric and applicability conditions | Grant rights to a source or automatically transfer a recipe to a new domain |
| Project recipe | Exact requirement, construction program, context/skill/model routes, settings, evaluators, repair and audit versions | Mutate after approval without the defined impact/review protocol |
| Composition | Typed links among family outputs, shared entities/timeline/units and alignment obligations | Treat passing components as proof of end-to-end correctness |

Harness extension operations should include interpreting a task, planning scenarios, constructing permitted inputs, planning/retrieving evidence, generating or deriving candidates, inspecting modality artifacts, evaluating, diagnosing failure, proposing bounded repairs and exporting. These are conceptual interfaces to specify; they are not a plugin loader already present in the repository.

Use declarative, validated configuration for supported differences. Reviewed application modules implement new behavior. Customer/skill text cannot supply arbitrary executable code or dynamic imports to trusted API workers. Custom code evaluation requires its own reviewed isolated execution boundary. Keep extension compatibility and negative tests versioned.

## 3. End-to-end lifecycle

```mermaid
flowchart TD
    A[Customer outcome and authorized inputs] --> B[Capability, rights and feasibility assessment]
    B --> C[Requirement, coverage and evaluator specification]
    C --> D[Source preparation and reference review]
    D --> E[Scenario and legitimate input construction]
    E --> F[Bounded evidence retrieval and sufficiency check]
    F -->|Gap or conflict| G[Hold and scoped research or clarification]
    G --> D
    F -->|Eligible evidence| H[Controlled method experiments]
    H --> I[Fresh qualification and representative preview]
    I --> J[Scoped customer feedback and approval]
    J --> K[Frozen recipe and separate production grant]
    K --> L[Microbatch production and audits]
    L -->|Failed audit| M[Stop admission and quarantine affected scope]
    M --> H
    L --> N[Independent release and evidence delivery]
    N --> O[Optional checkpoint improvement cycle]
```

The actual controller can revisit interpretation or evaluator design when evidence shows either is wrong. Loops have declared budgets, iteration/attempt limits and stopping conditions. An artifact that exists is not automatically ready for the next stage.

Keep five evidence populations separate: development/diagnosis; judge/preference calibration; representative customer preview; fresh recipe qualification; protected downstream acceptance tests. Depending on the contract, fresh qualification may precede the preview and be repeated after material feedback. Freeze their roles and never repurpose a repeatedly optimized set as fresh evidence.

## 4. Task-first input construction

Construct a scenario specification before its final target: entities, permissible world/state, available evidence, nuisance variables, constraints, desired capability, answerability and oracle. Separate challenge variables from generation artifacts. A recipe may derive a checkable target from a constraint system or select a task from authorized records; it need not begin with a language-model completion.

Use at least two sources of task evidence where permitted: authentic authorized task patterns and deliberate coverage/edge-case construction. A generator can invent variations, but cannot silently label an invented scenario as observed reality. Record whether a case is authored, generated, transformed, recorded or verified under a specified oracle.

Check the input available to the eventual consumer. Do not leak reference answers, future facts, hidden evaluation annotations, private grading criteria or unavailable modalities into learner input. Evaluator-only references remain in a separately protected evidence channel. Concise inspectable rationale, calculations and tool outcomes may be delivered where appropriate; private provider chain-of-thought is not required or reconstructed.

Compare task-construction strategies on controllable dimensions and fresh source groups. Reject "diversity" produced only by names, wording or cosmetic style changes. Track source/scene/episode/entity/template lineage and semantic clusters when a qualified method exists. Human review is needed when coverage labels or difficulty assignments are uncertain.

## 5. Typed record and artifact proposal

Replace the current text-only assumption with a backward-compatible, versioned envelope. The exact schemas are a code-entry deliverable, not implemented below.

| Contract | Required concepts |
|---|---|
| RequirementContract | Consumer task, modalities, input boundary, target semantics, coverage, hard/soft requirements, rights/purpose, risk and exclusions |
| ScenarioSpec | Scenario identity/group, difficulty dimensions, latent authoring constraints, observable inputs, answerability, oracle and source linkage |
| ArtifactRef | Project ID, immutable hash/key, MIME/type, bytes, provenance, parser/transform version, rights and current eligibility |
| DataRecord | Record/group/split IDs, typed inputs/targets, task/recipe version, evidence class and lineage; no giant media blobs in database rows |
| EvidencePlan / Pack | Required facts/observations, eligible source versions, exact spans/regions/times/frames/units, coverage gaps, conflicts and context budget |
| EvaluationSpec / Result | Rubric/version, applicability, oracle, item-level obligations, score denominators, uncertainty, errors/disagreements and evidence refs |
| RecipeSnapshot | Full task/input/context/prompt/skill/route/evaluator/repair/audit/software versions and intended support envelope |
| ReleaseManifest | Actual released count/files/hashes, parent/deltas, coverage, checks, rights, unresolved limits and permitted-use statement |

Typed payloads include text turns/spans; image regions and masks; video tracks/intervals/time bases; audio channels/speakers/intervals; table schemas/keys/units; action observations/tool calls/state transitions; and spatial frames/transforms/poses. Explicit alignment links connect them. An image caption string cannot stand in for a mask or action trace; an ungrounded robot-action string cannot stand in for an observed trajectory.

Metadata belongs in Neon; immutable bytes and manifests use the artifact port targeting private R2. Candidate retrieval indexes remain project-scoped and replaceable. No graph database, new vector vendor, inference server or always-on index service is selected by this proposal.

## 6. Context preparation and web research

Start with a project ContextPlan and an information-needs matrix. For each need specify whether it is public/private, current/historical, required/optional, potentially conflicting, authority-sensitive and available to the eventual consumer. Match it to source/observation evidence and a freshness policy. Context may include an original document, structured table, image region, audio interval, tool schema or calibrated spatial observation. Text summarization is a derivative, never an automatic replacement for those originals.

Project-wide information coverage is distinct from a row's required evidence. Map each scenario to the relevant subset and its dependencies; do not force every project need into every row or omit a necessary exception to fit top-k. Aggregate coverage is evaluated across the corpus. A candidate that introduces a new material claim creates a new support obligation and can fail the post-generation check even if its original evidence plan was sufficient.

Capture source identity/edition, publisher, URI/artifact hash, provenance, rights/purpose/retention, publication time, capture time, first-known availability, effective interval, jurisdiction, language, parser/OCR version, parentage and review status. Unknown fields remain unknown. Legal edition applicability and financial facts need qualified domain interpretation; source ranking alone cannot establish them. A date string entered by an owner is an assertion with provenance, not an automatic verification.

Maintain a protected separation between raw input and normalized/derived forms. Bound uploads, decompression, parsing/OCR, chunk/region counts and transformation resources; defend URL/redirect fetches against private networks and oversized or malicious content. These parsers/fetchers are future reviewed components. The current UTF-8 text/Markdown limit remains until they are implemented and tested.

Proposed retrieval path:

1. Apply project, split/purpose, current rights and source eligibility filters before exposing candidates.
2. Construct queries from the specific scenario and information needs, not only the project topic. In a sequential task, use only currently observable state.
3. Compare indexed lexical retrieval with hybrid candidates. Re-ranking, query decomposition and semantic compression are interventions to qualify, not unconditional additions.
4. Select complementary evidence that covers obligations while retaining scope, units, negation, tables/footnotes and temporal context. Avoid repeated near-identical chunks from one source crowding out an exception or conflict.
5. Enforce a row-wide model-specific token/media budget including instructions, demonstrations, provenance, tool schemas and output headroom. Character count is only the current local control; it is not a token guarantee.
6. Check evidence sufficiency and contradictions. A retrieval score is not confidence in an answer. Return supported, conflicting, missing, stale, ineligible or unverifiable needs explicitly.

Measure retrieval failures independently of generation failures, motivated by [RAGChecker's diagnostic separation](https://arxiv.org/html/2408.08067v2). Our proposed neutral/contradictory/missing states go beyond a single entailment score and need human calibration. Judge certainty must not replace unavailable source evidence.

### Public search boundary

Use the existing OpenAI native web-search seam as a candidate discovery adapter after route/account/budget approval. Send an approved public query, not raw internal documents, customer rows, account details or private tool outputs. A generated query must satisfy a reviewed disclosure policy; a content classifier or a prompt asking for secrecy is insufficient authority. Queries outside that policy require review/clarification.

Store search query scope, provider/requested-observed route, retrieval time, citations, consulted sources and usage receipt. Label provider-generated research notes as notes. Acquire necessary permitted original excerpts/documents through a reviewed fetch/import path when the factual contract requires them. Source links and generated citation offsets are not original-page span verification. Respect usage and storage terms; do not indiscriminately archive sites.

No live search, provider price, storage/retention guarantee, route eligibility or automatic private-data egress is granted here. The current local composition remains fixture-only. Provider-specific settings and monetary accounting must be qualified before activation.

### Snapshot evolution and row gaps

Before preview, exploratory research may create candidate corpus versions within its grant. A qualified recipe pins the evidence policy and exact snapshot(s). After approval, an evidence gap holds the affected work. Candidate evidence is captured/reviewed and its impact assessed. A changed fact, jurisdiction, source edition, target, method or evaluator requires affected requalification and approval. Nothing silently joins an approved corpus.

The current implementation conservatively invalidates unfinished work when the current snapshot changes. Targeted impact analysis is a proposed extension: keep immutable baseline plus reviewed addendum references, identify dependent rows/slices, then renew affected grants. It must not weaken existing mandatory gates without explicit review. Revocation is checked even for pinned historical sources.

Already delivered files cannot be recalled from a customer's device. A withdrawal process can flag affected releases/rows, publish a replacement/tombstone and show an in-product notice; any external notification channel needs authorized communication. Retention/deletion must distinguish stored bytes, derivatives, indexes, caches, exports and metadata-only audit obligations.

## 7. Research strategy and input-program search

A strong comparator is a well-specified direct method using eligible context and the same output/evaluation contract. Candidates include scenario/state-first generation, independent alternatives followed by qualified selection, solver/constraint-derived targets, evidence-directed generation and selective repair. Choose by task evidence, not a universal swarm size.

Separate changes to task distribution, input construction, context, instructions/demonstrations, model/route, sampling, repair and evaluator. If several change together, report a bundled effect. Freeze evaluation while optimizing a candidate and qualify the evaluator itself separately. [DSPy](https://arxiv.org/abs/2310.03714) and [GEPA](https://arxiv.org/abs/2507.19457) motivate structured optimization; neither framework or performance claim is adopted automatically.

Keep a bounded hypothesis ledger: unresolved decision, expected observation, eligible inputs/routes, matched groups, comparison, metrics, stop rule and maximum exposure. Allocate more work only when it can change a material decision. Sometimes the next useful action is source acquisition, expert adjudication or customer clarification rather than another generation attempt. Use the twenty-candidate pool to shortlist eligible, complementary routes; do not invoke every candidate per row.

## 8. Evaluation, feedback and production

Use [the evaluation specification](EVALUATION.md) before producing targets. Preference calibration uses blind comparisons and scoped feedback, separate from representative previews and sealed qualification. Record whether feedback applies to a row, category, distribution, style or entire task. A request for friendlier prose should not change factual policy; a new target task requires a new contract.

Customer preview uses the intended production recipe and exposes representative difficult/uncertain cases. Do not cherry-pick outputs, hide the unknown fraction or replace the approved method for scale without qualification. Bind requirements, scenario/input program, evidence, skills, provider routes, evaluator bundle, quantities, rights, audit policy and spend together.

Run microbatches with record checks, early-batch and rolling slice audits, anomaly/event-triggered checks, the existing 25/50/75/85-percent assurance checkpoints and final independent review. Percentages use currently qualified count, not attempted count. Set budgets for audits and replacements at admission. A failed critical gate stops new admission and bounds in-flight work; counts can decrease on quarantine/revocation.

Release an immutable dataset version plus data card, manifests, supported consumer formats, coverage and evaluation evidence, source/rights limitations, accepted/rejected/unknown accounting and reproducible procedure metadata. Exact external-model output replay is not guaranteed; captured immutable inputs/outputs/receipts support audit replay. Fresh provider re-execution is a new attempt under scope and budget.

## 9. Existing-dataset improvement

Preserve the current checkpoint and original schema/labels before diagnosis. Cheap whole-corpus checks cover structure, parse integrity, exact duplication, groups and known schema/distribution constraints. Development diagnosis combines representative coverage, rare/high-risk cases and suspected-defect clusters; a separate probability sample supports population claims. A diverse sample of 500 out of 10,000 is not automatically a population certificate.

Proposals include update, add, remove, quarantine, relabel, source refresh and task/input reconstruction. Each needs row/checkpoint preconditions, before/after artifact references, scope, rationale, lineage, evaluator evidence and uncertainty. Preserve hard cases and coverage; deleting low-scoring records can make apparent quality improve while harming the target task. Apply discovered rules to fresh groups and unchanged control slices before scaling.

For multimodal edits, invalidate dependent annotations/alignment as well as edited bytes. A crop changes coordinates; an audio time stretch changes alignments; a financial restatement changes derived labels. Release a child checkpoint with an explicit delta and impact report, never overwrite the original. Protected tests stay out of diagnosis, repair prompts and retrieval.

## 10. Execution and scaling within the current HLD

Cloud Run API/private workers admit durable operations through PostgreSQL transactions and the outbox; Cloud Tasks delivers, and Jobs handles justified bounded long work. Remote async jobs persist provider IDs, exit and reconcile via authenticated callbacks or bounded polling. There is no untracked long-lived in-process research loop.

Reserve worst-case authorized exposure for generation, search, judging, media decoding, selection, repairs and qualification. Keep currency in declared integer units; fixtures are not currency. One attempt controller owns SDK/queue/provider retry behavior. Ambiguous submissions retain exposure until evidence or an explicitly authorized duplicate-risk decision. Pipeline caps, in-flight limits, cancellation and deletion policies apply across harnesses/compositions.

Separate API, generation, parser/media validator, evaluator and any future sandbox identities/queues/resource limits. Generated code and untrusted documents cannot execute in a trusted API worker. Cloud Run Jobs by itself is not a demonstrated sandbox for arbitrary code: that design and escape/network/resource controls remain a blocker for advertising execution-verified coding capabilities.

Inference stays external, including model-based embeddings/judges and modality endpoints. Deterministic parsing, transforms, arithmetic, geometry and checks may run in bounded workers after review. We do not add locally hosted detector/judge weights just because a benchmark uses them. For any candidate evaluator requiring weights, obtain a qualified external equivalent or classify the capability as pending/human-reviewed. Complex tabular synthesis may need a suitable external route; prompting a general LM is not assumed to reproduce arbitrary joint distributions.

MLflow is optional metadata-only projection from canonical evidence. Query/source/media/row contents stay out of general telemetry. Model registry, research results, reusable skills and evaluation artifacts carry applicability and rights. No client/project assets cross project boundaries; generic code/knowledge reuse needs a clean, explicitly permitted provenance path.
