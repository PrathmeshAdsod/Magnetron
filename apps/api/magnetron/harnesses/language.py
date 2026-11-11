"""Legacy fixture bridge and honest evidence. No semantic evaluator is configured."""
import hashlib
from pathlib import Path

from ..contracts import Row
from ..artifacts import digest
from ..evaluation import decide
from ..science_contracts import CheckSpec, DataRecord, EvaluationPlan, Finding, TextPart, VersionRef

IMPLEMENTATION_DIGEST = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
FIXTURE_RECIPE = VersionRef(id="authored-policy-fixture", version="2.0.0", digest=IMPLEMENTATION_DIGEST)
MECHANICAL = VersionRef(id="typed-record-validator", version="1.0.0", digest=IMPLEMENTATION_DIGEST)
UNAVAILABLE = VersionRef(id="semantic-evaluator-unavailable", version="1.0.0", digest=IMPLEMENTATION_DIGEST)
FIXTURE_PLAN = EvaluationPlan(id="language-fixture-evidence", version="1.0.0", purpose="fixture_mechanics", checks=(
    CheckSpec(key="record_contract", scope="record", method="deterministic", evaluator=MECHANICAL),
    CheckSpec(key="task_correctness", scope="record", method="unavailable", evaluator=UNAVAILABLE),
    CheckSpec(key="source_support", scope="record", method="unavailable", evaluator=UNAVAILABLE),
))


def adapt_legacy_row(project_id, requirement_digest, raw, recipe=None):
    row = Row.model_validate(raw)
    if row.quarantined:
        raise ValueError("Quarantined rows are not candidates for the fixture bridge")
    return DataRecord(project_id=project_id, id=row.id, family="Language & Reasoning", scenario_id=row.id,
        requirement_digest=requirement_digest, recipe=VersionRef.model_validate(recipe) if recipe is not None else FIXTURE_RECIPE, partition=row.split, group_ids=("legacy-group-" + digest(row.group),),
        coverage=(row.category,), origin="authored_fixture", parts=(
            TextPart(id="input", role="learner_input", text=row.input),
            TextPart(id="target", role="target", text=row.target),
        ))


def fixture_science(project_id, requirement_digest, rows, recipe=None):
    records, evaluations = [], []
    for row in rows:
        record = adapt_legacy_row(project_id, requirement_digest, row, recipe)
        findings = (
            Finding(project_id=project_id, subject_digest=record.fingerprint, check_key="record_contract", evaluator=MECHANICAL, outcome="pass", reason_code="typed_record_valid"),
            Finding(project_id=project_id, subject_digest=record.fingerprint, check_key="task_correctness", evaluator=UNAVAILABLE, outcome="unknown", reason_code="semantic_evaluator_not_implemented"),
            Finding(project_id=project_id, subject_digest=record.fingerprint, check_key="source_support", evaluator=UNAVAILABLE, outcome="unknown", reason_code="retrieval_is_not_verified_support"),
        )
        verdict = decide(FIXTURE_PLAN, findings, project_id=project_id, subject_digest=record.fingerprint, partition=record.partition)
        records.append(record.model_dump(mode="json"))
        evaluations.append(verdict.model_dump(mode="json"))
    return {"schema_version": "fixture-science-v1", "record_schema": "data-record-v2", "evaluator_plan": FIXTURE_PLAN.model_dump(mode="json"), "evaluator_plan_digest": FIXTURE_PLAN.fingerprint, "records": records, "evaluations": evaluations, "capability_qualified": False}
