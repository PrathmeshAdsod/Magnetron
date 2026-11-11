# Primary-source evidence ledger

Inspected 7 November 2026. Only primary research, official benchmark/project material and official documentation are used for external claims. Older studies motivate failure tests; their model scores are not current provider rankings. No benchmark data, model weights or customer records were downloaded, installed, trained on or submitted to a provider.

Inspection depth is explicit: **abstract** means bibliographic page/abstract only; **selected sections** means the linked full text was opened and specified methods/limitations were read; **official page** means the relevant documentation text was read. No assertion that every cited paper was read cover to cover. Search snippets and unopened links are excluded from the evidence below.

## Task construction, agents and prompt programs

| ID / source | Inspected evidence | Design implication / limit |
|---|---|---|
| S01 · [IFEval](https://arxiv.org/abs/2311.07911), 2023 | Abstract: instruction adherence can include mechanically verifiable requirements. | Use deterministic checks for explicit constraints. Passing such checks is not semantic correctness, useful difficulty or reasoning quality. |
| S02 · [SWE-Bench Pro V2](https://arxiv.org/html/2610.24206v1), October 2026 | Selected methodology/defect taxonomy: specification/test contradictions, missing requirements, leakage, insufficient tests and verifier/environment defects; clean re-grading and network restrictions. | Audit the benchmark and evaluator as well as candidate code. Its reported rates are not Magnetron results; we neither adopted its data nor validated its performance claims. |
| S03 · [OSWorld 2.0](https://osworld-v2.xlang.ai/), 2026 project | Official abstract/scope: long workflows, changing interfaces, intermediate state and professional cross-source tasks. | Episode-level states and outcomes matter alongside individual actions. Benchmark computer environments do not authorize operating real customer accounts. No environment was launched. |
| S04 · [tau-bench](https://arxiv.org/abs/2406.12045), 2024 | Abstract: policy/tool interaction, terminal database-state evaluation and repeated-trial reliability. | Check state invariants and prohibited intermediate actions, and repeat trials. Its user emulator is a research setup, not a new Magnetron simulation product. |
| S05 · [DSPy](https://arxiv.org/abs/2310.03714), 2023 | Abstract: structured LM programs and metric-driven optimization of modules/demonstrations. | Version the complete prompt/input program. Not adopting a framework, training runtime or claimed performance lift. |
| S06 · [GEPA](https://arxiv.org/abs/2507.19457), revised February 2026 | Abstract: feedback-informed prompt evolution, evaluated candidates and complementary strategies. | A candidate approach for bounded research. No unreviewed self-modification, assumption of superiority or permission to read sealed sets. |
| S07 · [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798), revised 2024 | Abstract: intrinsic self-correction without external feedback struggled in the tested reasoning settings. | Compare repair against no-repair controls with independent feedback. This is not a universal conclusion about all November 2026 models. |

## RAG, citations and evaluator reliability

| ID / source | Inspected evidence | Design implication / limit |
|---|---|---|
| S08 · [RAGChecker](https://arxiv.org/html/2408.08067v2), 2024 | Selected framework and limitations: claim extraction/entailment; separate retrieval and generation diagnostics; limitations in retrieval nuance and handling neutral versus contradictory claims. | Decompose failures and preserve contradiction/unknown as distinct. The extractor/checker can err; no automatic adoption of paper scores or best settings. |
| S09 · [ALCE](https://arxiv.org/html/2305.14627v2), 2023 | Full-text page opened; abstract/method framing on fluency, correctness and citation quality inspected. | Citation presence and answer fluency cannot stand in for support/completeness. No claim that generated citations are source excerpts. |
| S10 · [RAGTruth](https://arxiv.org/abs/2401.00396), revised 2024 | Abstract: unsupported and contradictory claims can persist with retrieved context; manually annotated errors. | Include grounded-but-wrong and source-contradicting candidates in evaluator calibration. We did not use the corpus or reproduce the findings. |
| S11 · [Judging LLM-as-a-Judge](https://arxiv.org/html/2306.05685v4), 2023 | Full-text page opened; abstract/bias framing on position, verbosity, self-enhancement and reasoning limitations inspected. | Blind identities, counterbalance order, calibrate by task and inspect disagreements. Paper-level human agreement does not transfer to our domains. |
| S12 · [OpenAI evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | Official guidance on task-specific tests, human calibration and continuous evaluation, also inspected in preceding discussion. | Principles only. Magnetron owns its evaluators and evidence; no hosted evaluation service, availability or persistence dependency is assumed. |
| S13 · [OpenAI RAG/accuracy guidance](https://developers.openai.com/api/docs/guides/optimizing-llm-accuracy) | Official retrieval-versus-generation failure distinction, inspected in preceding discussion. | Evaluate useful context and its use separately. This is not evidence that adding more context or a particular retriever always helps. |

## Images and video

| ID / source | Inspected evidence | Design implication / limit |
|---|---|---|
| S14 · [GenEval](https://arxiv.org/html/2310.11513v1), 2023 | Selected framework and limitations: compositional object/count/position/attribute checks; detector class/style limits. | Use atomic visual obligations, then calibrate detectors on the actual domain. Detection failure is not reliable evidence of absence. |
| S15 · [TIFA](https://arxiv.org/abs/2303.11897), revised 2023 | Abstract: prompt-derived questions and VQA-based faithfulness evaluation. | Candidate complementary evaluator, not a standalone truth oracle. Need negative questions and question-quality checks. |
| S16 · [What makes a good metric?](https://arxiv.org/abs/2412.13989), 2024 | Abstract: construct-validity tests, visual/language insensitivity and possible VQA text shortcuts. | Test whether scores depend on actual pixels and detect relation changes. Findings concern tested metrics/settings; no universal dismissal. |
| S17 · [T2IScoreScore / TS2](https://arxiv.org/abs/2404.04251), revised 2024 | Abstract: ordered semantic errors and difficult natural failures used to evaluate evaluators. | Combine controlled corruptions and naturally occurring failures; do not assume model-based evaluation improves on simpler comparators. |
| S18 · [VBench](https://github.com/Vchitect/VBench), official project | Official README/task dimensions, inspected as methodology reference. | Separate temporal, consistency, semantic and visual dimensions; no installation or current leaderboard comparison. |
| S19 · [VBench 2.0](https://arxiv.org/html/2503.21755v2), revised 2025 | Selected suite and evaluation-limitations section: intrinsic versus superficial faithfulness, difficult anatomy/motion/3D evaluation and generalization concerns. | Require interval/entity/constraint checks and qualified specialists or human review. Appearance is not physical verification. No local specialist weights or simulator added. |

## Audio, tables and spatial records

| ID / source | Inspected evidence | Design implication / limit |
|---|---|---|
| S20 · [FLEURS](https://arxiv.org/abs/2205.12446), 2022 | Abstract: multilingual speech tasks spanning recognition, language ID, translation and retrieval. | Language/speaker/task slices matter. Read-speech evaluation does not establish overlapping-conversation, code-switching or synthesis quality. |
| S21 · [HEAR: Holistic Evaluation of Audio Representations](https://arxiv.org/abs/2203.03022), 2022 | Abstract: speech, environmental sound and music across clip and event-related tasks. | Audio is broader than transcription. This is representation research, not a TTS-quality or production-privacy certification. |
| S22 · [ITU-T P.808, June 2021](https://www.itu.int/itu-t/recommendations/rec.aspx?rec=P.808) | Official summary/status page: guidance for crowdsourced speech-quality listening studies. | A basis for controlled listener studies; no claim that Magnetron complies with the full recommendation. Listener language, environment and task still need design. |
| S23 · [SynthEval](https://arxiv.org/html/2404.15821v1), 2024 | Full-text page opened; abstract/framework framing on fidelity, utility and privacy dimensions inspected. | Evaluate these separately by task and data type. A fidelity metric is not a formal privacy guarantee. No library adopted. |
| S24 · [TSGBench](https://arxiv.org/html/2309.03755v2), 2023 / VLDB 2024 | Full-text page opened; abstract/framework framing on multi-measure and cross-domain evaluation inspected. | Require temporal structure and generalization tests; a single predictive proxy is insufficient. No generated-series experiment or model training performed. |
| S25 · [Open X-Embodiment](https://arxiv.org/abs/2310.08864), revised May 2025 | Abstract: standardized heterogeneous robot records and embodiment/task diversity. | Pin embodiment/action/frame semantics. Dataset-level findings do not establish safe control or permission to reuse every constituent dataset. |
| S26 · [DROID dataset documentation](https://droid-dataset.github.io/droid/the-droid-dataset) | Official schema: episode steps, camera observations, action/proprioception and raw/RLDS forms. | Preserve synchronized raw evidence and calibration; validate conventions against authoritative artifacts. Docs/schema can drift; no data download or robot operation. |

## Assurance, privacy, provenance and domain sources

| ID / source | Inspected evidence | Design implication / limit |
|---|---|---|
| S27 · [NIST SP 800-226, final March 2025](https://csrc.nist.gov/pubs/sp/800/226/final) | Official final-publication scope/abstract: mathematical privacy guarantees have implementation hazards. | No differential-privacy or anonymity claim from novelty/distance tests. Formal privacy, if required, needs a separate reviewed mechanism and accounting. |
| S28 · [NIST proportion confidence intervals](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) | Official binomial proportion uncertainty guidance. | Quantify audit uncertainty. The zero-failure example in EVALUATION is a stated mathematical derivation under independent Bernoulli assumptions, not a NIST endorsement of a Magnetron threshold. |
| S29 · [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | Official risk/mitigation guidance includes indirect and multimodal sources, least privilege and adversarial testing. | Enforce tool/data boundaries outside prompts. No claim that prompt text, RAG or a classifier eliminates injection. |
| S30 · [NIST AI 600-1](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence), 2024 | Official publication scope: voluntary generative-AI lifecycle risk profile. | Structure an owned risk/assurance record; this citation grants no compliance certification or legal approval. |
| S31 · [Datasheets for Datasets](https://arxiv.org/abs/1803.09010), revised 2021 | Abstract: document dataset motivation, composition, collection and recommended uses. | Ship provenance, methods, permitted use and limits with evidence. No dataset quality follows from documentation alone. |
| S32 · [Data Cards](https://arxiv.org/abs/2204.01075), 2022 | Abstract: purposeful, audience-oriented documentation across a dataset lifecycle. | Treat the evidence report as a customer deliverable with traceable technical detail, rather than a green score badge. |
| S33 · [SEC EDGAR data API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | Official read-side submissions/XBRL scope, units/taxonomies/period caveats. | A potential primary-source connector for authored financial-research cases, subject to access terms and versioning. No filings fetched and no financial/legal conclusion produced. This is not the EDGAR filing-submission API. |

## Source interpretation rules

Reported external findings are condition-specific. We use them to derive tests and hypotheses, not to declare a best provider, metric, orchestration framework or proprietary advantage. Selected full-text sections do not establish that a benchmark's implementation is safe to execute in our workers. Dataset/code licenses, model/provider terms, intended training use, regional/data controls and redistribution rights require route/artifact-specific review before adoption.

The cases, workflows, statistical acceptance proposals and commercial boundaries in this package are Magnetron design proposals. Their case-specific details are authored here, not copied benchmark tasks or claimed results from the cited papers. Source citations adjacent to a design identify the motivation; they do not imply the source endorsed or tested Magnetron.
