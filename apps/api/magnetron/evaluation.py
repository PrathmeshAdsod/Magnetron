"""Fail-closed aggregation; no provider SDK, averaging, spend or release authority."""
from .science_contracts import EvaluationDecision, EvaluationPlan, EvaluationSubject, Finding


def decide(plan, findings, *, project_id, subject_digest, partition, subject_scope="record"):
    plan = EvaluationPlan.model_validate(plan)
    subject = EvaluationSubject(project_id=project_id, digest=subject_digest, partition=partition, scope=subject_scope)
    if any(c.scope != subject.scope for c in plan.checks):
        raise ValueError("Evaluation plan and subject scopes differ")
    checks = {c.key: c for c in plan.checks}
    observed = {}
    for raw in findings:
        result = Finding.model_validate(raw)
        expected = checks.get(result.check_key)
        if result.check_key in observed or expected is None:
            raise ValueError("Duplicate or undeclared evaluation check")
        if result.project_id != project_id or result.subject_digest != subject_digest or result.evaluator != expected.evaluator:
            raise ValueError("Evaluation binding does not match project, subject or pinned evaluator")
        if any(e.project_id != project_id or e.purpose != partition for e in result.evidence):
            raise ValueError("Evaluation evidence has a different project/purpose")
        if expected.method == "unavailable" and result.outcome != "unknown":
            raise ValueError("An unavailable evaluator cannot supply a verdict")
        observed[result.check_key] = result
    missing = tuple(c.key for c in plan.checks if c.key not in observed)
    failures = tuple(c.key for c in plan.checks if c.mandatory and c.key in observed and observed[c.key].outcome == "fail")
    outcomes = {f.outcome for f in observed.values()}
    if failures:
        outcome, gate = "fail", "fail"
    elif "error" in outcomes:
        outcome, gate = "error", "hold"
    elif missing or "unknown" in outcomes:
        outcome, gate = "unknown", "hold"
    elif "fail" in outcomes:
        outcome, gate = "fail", "hold"
    else:
        outcome, gate = "pass", "pass"
    return EvaluationDecision(project_id=project_id, partition=partition, subject_scope=subject_scope, subject_digest=subject_digest, plan_digest=plan.fingerprint, outcome=outcome, gate=gate, missing_checks=missing, failed_mandatory=failures, findings=tuple(observed[c.key] for c in plan.checks if c.key in observed))
