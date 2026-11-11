# Evaluation and assurance specification

Status: proposed design and unrun qualification plan. No evaluator below is newly qualified. Thresholds, human/adjudication scope and live budgets must be agreed for the actual workload. This file cannot authorize production or weaken current gates.

## 1. Evaluation defines the product claim

Start with the claim a customer will rely on: a patch works under a declared environment; a citation supports a claim for a specified edition; an object relation is visible; a spoken number is correct; a series preserves a particular dependency; a spatial label uses the correct frame. "High quality" is too vague to grade or sell.

For every criterion record construct/meaning, applicable slice, reference/oracle, measurement procedure, failure severity, uncertainty, thresholds, owner and evidence retention. Define the consumer's input boundary and valid alternative outputs. Separate mandatory correctness/rights/security gates from customer-relative quality and dataset-level distribution requirements.

The design is motivated by direct instruction checks [S01](SOURCES.md), citation/claim diagnostics [S08–S10](SOURCES.md) and modality-specific/critical meta-evaluations [S14–S19](SOURCES.md). These references are not proof that any selected metric is reliable for our tasks.

## 2. Layered evidence

| Layer | Checks / evidence | What it does not prove |
|---|---|---|
| Operational | Authorized intent, receipt identity, complete artifact capture, hash/integrity, state/cost reconciliation | Scientific or task correctness |
| Structural | Typed schema, parsing, units/types, media decoding, keys, boundaries/alignment | Semantic truth or complete observations |
| Deterministic task | Arithmetic, constraints, query/state invariants, geometry, clean code tests where qualified | Correct specification/oracle or all unseen cases |
| Grounding/applicability | Claim/source/region/interval support, edition/jurisdiction, temporal eligibility, observability | Source truth, original rights or universal domain applicability |
| Semantic/domain | Qualified rubric judgments and expert adjudication for substantive correctness and usefulness | Correctness outside the qualification envelope |
| Dataset | Coverage, difficulty/distribution, diversity, duplicates, leakage, subgroup errors, calibration | Downstream learning gains by itself |
| Downstream/operational acceptance | Authorized independent consumer evaluation and staged reliability checks | Universal performance, future behavior or undeclared uses |

Use model-based judges only through eligible external routes and approved data scope. Do not install a benchmark's local detector/embedding/judge weights as an inference service. Deterministic validators can run in reviewed bounded workers. Missing qualified tooling means conditional/human-reviewed/unsupported status, not a fabricated pass.

## 3. Results and release logic

Each applicable check returns pass, fail, unknown or error, with evidence and version; a genuinely inapplicable check needs an approved applicability reason. Model confidence, API success and customer preference are not substitute results.

- Any mandatory failed check blocks the relevant record/batch/release. A weighted average cannot offset it.
- Unknown/error on a required check keeps the affected scope unqualified; escalate, obtain evidence or stop under budget.
- A correctly labelled *unanswerable task* can qualify if the task contract and its oracle establish unanswerability. That is distinct from our evaluator failing to determine whether a candidate is correct.
- Repair, adjudication and replacement are new traceable actions. Original failures and costs stay in the evidence history.
- A critical shared issue can affect a recipe, source, evaluator or entire distribution, not just the record where it was first noticed.
- Repeatedly changing thresholds after failures invalidates the experiment. Requirement changes receive new versions and appropriate review.

Keep raw candidate count, valid artifacts, unique eligible records, qualified records, preference decisions, quarantines, replacements and released records separate. Report unknown fractions and evaluation coverage explicitly. One record with multiple API attempts is not multiple independent qualified examples.

## 4. Evaluate the evaluators

Create a calibration collection from permitted development sources with known references where possible, independently adjudicated natural failures and deliberate corruptions. Include valid alternative solutions, ambiguous/underspecified tasks and cases where the oracle itself is wrong. Keep calibration separate from fresh qualification and sealed consumer tests.

Proposed protocol:

1. Write criterion-level human instructions and obtain independent domain-competent annotations. Adjudicate material disagreement; do not call majority consensus universal truth. Document annotator limits and conflict of interest.
2. Blind candidate provider, method, authoring intention and commercial preference where possible. The generator's proposed label is not evidence for the judge.
3. Use paired order swaps, style/verbosity controls and repeated judge runs when nondeterministic. The [LLM-as-judge study](https://arxiv.org/html/2306.05685v4) motivates these bias probes; its historical rates are not reused as our expected rates.
4. Test visual/audio dependence: replace or obscure the relevant artifact, permute references, remove a necessary sentence/footnote, reverse a temporal relation or corrupt a unit. A score insensitive to decisive evidence fails construct-validity review.
5. Include natural domain failures so a judge cannot succeed by recognizing synthetic corruption patterns. Hard negative sets need realism and expert checks too.
6. Measure false acceptance among actually invalid records, false rejection among valid records, abstention/error rates and agreement by failure severity, modality and contracted subgroup. Include uncertainty and actual denominators. A single global correlation is insufficient.
7. Separate judge selection/calibration from later recipe ranking. Optimize on development evidence only; freeze the evaluator bundle before fresh comparisons. Independently audit any metric used for automatic admission.
8. Recalibrate on material prompt/model/parser/source/route changes or observed drift. Preserve earlier evidence and do not rewrite historical results as if the new judge had always been used.

A multi-model panel helps only if its measured errors complement one another. Shared training, similar prompts or dependence on the same corrupted source can correlate its mistakes. Declare an abstention/adjudication path; disagreement is useful diagnostic evidence. Human effort and disclosure to human reviewers also require scope/access controls.

## 5. Family-specific evaluation obligations

### Language and grounded reasoning

Check input sufficiency, instruction/schema constraints, substantive obligations, unsupported additions, source coverage and applicability. Assess whether citations actually support the associated claims and whether necessary claims were omitted. [ALCE](https://arxiv.org/html/2305.14627v2) separates citation quality from fluent/correct-looking output; our domain authority and temporal checks are additional proposed requirements.

Distinguish a contradiction from absent evidence. Absence of a clause in an open corpus is not evidence a rule does not exist. Legal/accounting interpretations need domain-competent adjudication. Deterministic calculations and constraint witnesses supplement language judgments. Do not grade hidden chain-of-thought or reward verbose rationales as proof.

### Agents/coding/computer use

Evaluate independent specification consistency, artifact/action validity, actual terminal state and prohibited intermediate actions. A grader must check the admitted patch/trajectory in a clean qualified environment; no credit for manipulating tests, fixtures, dependencies, external state or expected-score files. [SWE-Bench Pro V2](https://arxiv.org/html/2610.24206v1) informs this task/verifier threat model; no part of its code is assumed safe for our runtime.

Repeat stochastic tasks under a predeclared attempt rule. Report one-attempt completion and repeated-trial reliability separately from best-of-N selection. Task/environment failure, model failure and measurement failure remain separate. Run network, filesystem, process, time and resource escape tests before any arbitrary-code capability is advertised.

### Images

Use atomic observable obligations: object existence/count, attribute binding, regions/relations, readable required text, invariant preservation and task-specific realism. Check a calibrated detector's applicable classes/styles and uncertainty; a missing detection is not necessarily an absent object. [GenEval](https://arxiv.org/html/2310.11513v1) supplies useful decomposition and explicitly limited detector applicability.

Question-based visual judges must be sensitive to actual pixels, phrasing/negation and correct/incorrect near-neighbors. [TIFA](https://arxiv.org/abs/2303.11897) is a candidate approach, while [construct-validity analysis](https://arxiv.org/abs/2412.13989) and [TS2](https://arxiv.org/abs/2404.04251) motivate independent meta-evaluation. An attractive image or high alignment embedding score cannot certify every compositional obligation.

### Video

Evaluate decoded whole-sequence structure, critical intervals, event boundaries/order, entity/state continuity, view/shot transitions and cross-modal timing. Sampling must be appropriate to the shortest relevant event; sparse frames alone cannot establish an event never occurred. Multiple correct clips do not certify a stitched narrative.

Keep visual quality separate from semantic/intrinsic faithfulness. [VBench 2.0](https://arxiv.org/html/2503.21755v2) discusses hard evaluator limitations for motion/anatomy/3D understanding. We require qualified specialists or expert review where general judges are insufficient, rather than treating physical plausibility as physical validation.

### Audio and speech

Check codec/channel/time integrity; language-appropriate transcript/character/word measures; critical entities, numbers and negation; speaker/turn attribution; event onset/offset; audibility and task-specific perceptual quality. Keep normalization policy visible so a formatting difference is not confused with a changed meaning.

Synthesis scripts and mix recipes are intentions, not full ground-truth descriptions of the waveform. Calibrate recognition/speaker/event judges across language, speaking style, overlap, noise and channel slices. Controlled listener review must specify language competence, devices/environment, tasks, ordering and exclusion rules. The [P.808 official summary](https://www.itu.int/itu-t/recommendations/rec.aspx?rec=P.808) motivates listening-study controls; no claim of full recommendation compliance is made.

### Tables and time series

Check schema/keys and business constraints; marginals, joint/conditional relations and tails relevant to the task; temporal autocorrelation/cross-series/seasonal behavior; missingness, units and availability. Relational validity, statistical fidelity, downstream utility, fairness and privacy are separate axes.

Compare utility on independently held-out real/authorized tasks where feasible, against a strong reference and no-op/baseline. A fixed query workload can provide utility evidence without building a training product. Train-on-synthetic/test-on-real or downstream learning claims require their own separately authorized consumer-side experiment; training/compression runtime remains deferred.

Empirical duplicate, nearest-neighbor, membership/attribute leakage probes can identify risk under their tested attacker model. They do not establish formal anonymity or differential privacy. [NIST SP 800-226](https://csrc.nist.gov/pubs/sp/800/226/final) motivates separate mathematical mechanism/accounting review for any requested DP claim. Some fidelity/privacy/rarity requirements may be incompatible within the available budget and must be reported as such.

### Robotics and 3D

Check original/derived evidence class, embodiment/action definitions, units/frame transforms, calibration, geometry, timing and actual visual/recorded labels. Independent transform round trips and static predicate checks are necessary but cannot establish robot feasibility or safety. Quarantine missing conventions rather than using plausible defaults.

Validate visibility and observability against learner modalities. Recorded source provenance and offline label consistency do not establish a policy's behavior in new physical conditions. No simulator or real robot operation is used to fill that evidence gap in this initial product.

## 6. Dataset-level and composition evaluation

Track coverage against the approved task distribution and must-cover slice obligations, with requested/eligible/qualified/released denominators. If a difficult slice has no qualified records, "overall pass rate" cannot hide it. Some combinations are impossible or unobservable; distinguish legitimate exclusions from failed coverage and review material scope changes.

Measure exact and semantic/perceptual near duplicates using qualified methods, plus lineage-aware counts. Different paraphrases/views of one source are not independent new evidence. Diversity includes meaningful entities, scenarios, constraint interactions, difficulty, source/site/scene/speaker/episode/embodiment and intended deployment contexts. Compare nuisance factors against labels to find shortcut learning risks.

Composition checks include shared entity identity, compatible units/frames, synchronized time bases, factual consistency, modality visibility, contradiction and end-to-end task completion. Validate final exported artifacts and annotations after every transform. A crop, resample, edit, stitch or coordinate change can invalidate downstream labels even when its component passes.

Protected grouping needs the largest meaningful dependence unit, not a single row. Candidate groups include source/document family, repository/version, entity, recording/session, scene, speaker, product family, machine/regime and robot episode/embodiment. Some require multiple grouping constraints. Record which independence assumptions remain untested.

## 7. Statistical evidence and audit design

Use probability sampling with recorded inclusion probabilities and suitable group/stratum handling for population claims. Keep deliberate hard-case/defect-enriched diagnosis separate; it is valuable for finding failures but biased for estimating population prevalence. Record adjudication/nonresponse/unknowns and do not quietly drop difficult-to-evaluate samples.

Plan experiments with a material effect/regression margin, risk severity, expected variability and unit of independence. Use matched groups for controlled comparisons; report per-slice uncertainty. Multiple candidate/slice selection and adaptive repeated peeking can inflate apparent improvements. Specify fixed analysis checkpoints or an appropriate pre-reviewed sequential method; discovery results need fresh qualification.

**Illustration, not a launch threshold:** for n independent, representative Bernoulli trials with zero observed failures, the exact one-sided 95% upper bound is `1 - 0.05^(1/n)`. At n=300 it is about 0.994%; at n=3,000 it is about 0.0998%. Thus zero observed failures in a small sample does not establish zero defects. These numbers follow from inverting `(1-p)^n = 0.05`; the [NIST guidance](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) provides the broader proportion-uncertainty context.

Those bounds are inappropriate if rows are dependent paraphrases, the audit was selected to be easy, evaluators miss errors, failures were repaired and excluded, or the sample was adaptively chosen without valid inference. For a finite population, clustered/weighted sample or imperfect judge, select the appropriate design and expert statistical review. No numeric risk tolerance is authorized by the illustration.

An audit policy must fund sufficient independent evidence for its risk claim. If the allowable budget cannot establish the requested assurance, report the remaining uncertainty or decline the claim. Never tune thresholds downward to complete an order.

## 8. Production, drift and improvements

Pin and recheck the requirement, task/input program, context/source eligibility, skills/prompts, routes, evaluator/rubric, repair policy, rights, count and budgets at admission. Separate customer approval, scientific qualification and release authority. A qualified preview is not a blanket permission for an altered production method.

Use early batches, per-record checks, rolling slice audits, anomaly/source/route-change triggers and the existing 25/50/75/85-percent checkpoints. Keep an independently selected review sample and final release review. Later quarantine/revocation decreases the qualified count. Bound in-flight tasks and halt new admission for affected shared failures.

Detect drift in task/source distributions, provider identities/behavior, parse quality, evaluator disagreement, reject/unknown rates, duplicate clusters and cost per usable output. Source updates alone do not automatically authorize a new production recipe. An affected dataset refresh is a child checkpoint with impact analysis and appropriate renewed review.

Repaired records retain original defects/costs. Re-run dependent checks and corpus-level coverage, not only the metric the repair targeted. Use unchanged controls and fresh cases to detect repair regressions. No-op remains a valid comparator when a proposed improvement harms the corpus.

## 9. Customer evidence and scientific accounting

Deliver a clear data card, version/delta manifests, declared task/input support envelope, provenance/rights, evaluator methods and calibration scope, coverage/error/unknown results with denominators, audit design/uncertainty, limitations and export integrity. Documentation is a product artifact informed by [Datasheets](https://arxiv.org/abs/1803.09010) and [Data Cards](https://arxiv.org/abs/2204.01075); it does not itself establish quality.

Keep the detailed internal ledger linked to immutable artifacts. MLflow receives only permitted metadata/digests; it is not the permission or release controller. Sensitive source/query/row/media contents require purpose/access/retention controls rather than general tracing.

Measure total attributable pipeline cost across research, generation, search, judging, selection, rejects, repairs, artifacts and release work. Report `cost per currently qualified unique record` and `cost per released record`; a zero denominator is undefined/no qualified yield, not free production. Distinguish measured API cost, reserved unknown exposure and estimated human/operating cost. All experiment arms must include their extra evaluator and repair expense.

## 10. Qualification exit conditions

A capability can advance only when its specific claims have executable contracts; permitted routes/artifacts and an explicit data boundary; reviewed validators and evaluator calibration; fresh grouped evidence on advanced/boundary/unknown cases; accepted uncertainty/regressions; complete cost/recovery/revocation behavior; a representative preview and scoped approval; and independent release/export checks. Missing physical, legal, privacy or learning evidence cannot be inferred from another category's pass.

The required evidence can demonstrate a bounded supported capability, show a remaining gap or establish that the request is not currently feasible. All three are legitimate research outcomes. None of the authored cases or published benchmark citations grants a qualification today.
