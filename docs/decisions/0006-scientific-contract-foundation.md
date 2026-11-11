# ADR-006 — Scientific contract foundation

7 November 2026. Status: implemented locally; capability qualification pending.

## Authority and bounded scope

The founder accepted the advanced-workflow research and instructed implementation step by step. This increment implements the first shared contract/evaluation layer from ADR-005. Subsequent local work is authorized within existing boundaries; paid calls, private-data transmission, cloud changes and deployment still require scoped approval.

## Problem and decision

The existing `Row` contract represents text input/target pairs and mechanical fixture checks. It cannot accurately represent media assets, protected evidence roles, coordinate frames, cross-modal links or evaluator uncertainty. Seven family enum values alone do not provide seven implemented scientific workflows.

Add strict, frozen, versioned requirement, scenario, record, artifact, evaluation and composition contracts. Use immutable tuples/nested models, tagged payloads, explicit purposes and project-scoped artifact keys. References are asserted metadata, not proof of existing bytes, rights, factual truth or alignment. Actual decoding and semantic qualification remain separate work.

Keep the catalog server-owned and read-only, with one `fixture_only` language bridge and six `contract_only` families. Each entry records its distinct evaluation obligations and four design-case IDs. No arbitrary code, plugin path, endpoint or permission can be registered by request content. Runtime skills/recipes require the next separately implemented policy-controlled loader.

## Evaluation and authority

An aggregation binds project, partition, subject digest, scope, declared checks and evaluator versions. Missing checks hold; unknown/error remain explicit; mandatory failures block. Undeclared, repeated, cross-project, swapped-subject or changed-evaluator findings are rejected. Unavailable evaluators can only produce unknown. Record/dataset/composition plans remain distinct. Aggregation never grants capability qualification, spending, customer approval or release authority.

The language bridge records structural contract success and explicit unknowns for task correctness and source support. Existing fixture checkpoint creation remains a local mechanical exercise, including when its scientific evidence is held. Real production remains disabled. No semantic gate was waived or falsely passed.

## Pinning and compatibility

New requirements pin the capability descriptor, evaluator plan, relevant source digests and Python/Pydantic versions in their existing immutable JSON payload. The enclosing spec digest and grants therefore bind those values. Admission and reconciliation recheck the binding. A change before submission cancels admission; an in-flight change quarantines output and preserves the observed fixture charge. Source pinning is an integrity/version control, not an independent security review or scientific calibration.

Preserve legacy rows and JSON/JSONL export. Add typed records/evidence alongside them in content-addressed creation artifacts; release independently reconstructs and compares the evidence. Unicode human group labels map to stable identifiers in the bridge while legacy rows preserve the original label. No database migration or new vendor/dependency is required.

Historical specs/checkpoints remain readable. Old specs missing the science binding need a newly saved requirement before further work; historical checkpoints without typed evidence return an explicit unavailable response. Old immutable artifacts are not rewritten. Review endpoints keep protected records/findings out and enforce project membership/owner access.

## Alternatives and limits

Rejected a breaking replacement of `Row`, six placeholder generators, a customer-editable runtime registry, and one generic model judge. The transitional fixture artifacts duplicate legacy/typed text for compatibility. Production media storage will use referenced bytes, not duplicate embedded payloads.

The GCP/Tasks/Jobs/Neon/R2/Firebase/API-only HLD is unchanged. No local inference, training/simulation runtime, cloud resource, provider experiment, customer data or new paid commitment is introduced. Revisit source-level pinning when a reproducible build manifest is available; preserve fail-closed version behavior during that transition.

Evidence, exact checks and outstanding gates: [scientific-contract readiness](../SCIENCE_CONTRACT_READINESS.md).
