"""Contract/security/compatibility evidence; no media generation or scientific benchmark."""
from copy import deepcopy
from typing import get_args

import pytest
from pydantic import ValidationError
from sqlalchemy import delete, select

from magnetron.artifacts import digest
from magnetron.contracts import Family
from magnetron.db import Checkpoint, Membership
from magnetron.execution_contracts import ResearchAuthorization
from magnetron.execution_models import SpecVersion, WorkItem
from magnetron.harnesses import registry
from magnetron.harnesses.language import adapt_legacy_row, fixture_science
from magnetron.ports import FixtureProvider
from magnetron.science_contracts import (
    ArtifactPart, ArtifactRef, CheckSpec, CompositionContract, DataRecord, EvaluationPlan, Finding,
    ImageRegion, ScenarioSpec, TextPart, TimeSpan, VersionRef,
)
from magnetron.evaluation import decide
from magnetron.scope import DomainError
from test_execution import setup, admit, current, finish, production, self_contained, spec_body

REF = VersionRef(id="test-oracle", version="1.0.0", digest=digest("authored test oracle, not qualified"))


def artifact(modality="image", project="project1", purpose="development", role="learner_input"):
    media = {"image": "image/png", "video": "video/mp4", "audio": "audio/wav", "table": "text/csv", "spatial": "application/vnd.magnetron.spatial+json"}[modality]
    return {"kind": "artifact", "id": "asset", "role": role, "modality": modality,
        "artifact": {"project_id": project, "key": project + "/asset.bin", "digest": digest("metadata fixture only"), "byte_size": 100,
            "media_type": media, "purpose": purpose, "rights_basis": REF.model_dump()},
        **({"frame": {"id": "camera1", "dimension": 3, "distance_unit": "m", "convention": "Right-handed camera frame; positive z points forward."}} if modality == "spatial" else {})}


def record(family="Language & Reasoning", asset=None):
    parts = [{"kind": "text", "id": "input", "role": "learner_input", "text": "A legitimate authored question."},
             {"kind": "text", "id": "target", "role": "target", "text": "An authored target, not a verified fact."}]
    if asset:
        parts.append(asset)
    return DataRecord(project_id="project1", id="case1", family=family, scenario_id="scenario1", requirement_digest=digest("requirements"), recipe=REF,
        partition="development", group_ids=["source1"], coverage=["complex case"], origin="authored_fixture", parts=parts)


@pytest.mark.parametrize("family,modality", [("Language & Reasoning", None), ("Agents & Computer Use", None), ("Images", "image"),
    ("Video", "video"), ("Audio & Speech", "audio"), ("Tables & Time Series", "table"), ("Robotics & 3D", "spatial")])
def test_seven_family_metadata_envelopes_round_trip_without_claiming_decoded_bytes(family, modality):
    value = record(family, artifact(modality) if modality else None)
    assert DataRecord.model_validate_json(value.model_dump_json()) == value
    assert DataRecord.model_validate(value.model_dump(mode="json")).fingerprint == value.fingerprint
    assert value.origin == "authored_fixture"


@pytest.mark.parametrize("family", ["Images", "Video", "Audio & Speech", "Tables & Time Series", "Robotics & 3D"])
def test_text_descriptions_cannot_replace_modality_artifacts(family):
    with pytest.raises(ValidationError, match="typed modality artifact"):
        record(family)


@pytest.mark.parametrize("project,purpose", [("project2", "development"), ("project1", "sealed"), ("project1", "qualification")])
def test_record_rejects_cross_project_and_protected_purpose_references(project, purpose):
    with pytest.raises(ValidationError, match="project/purpose"):
        record("Images", artifact(project=project, purpose=purpose))


@pytest.mark.parametrize("key", ["project2/asset", "project1/../secret", "project1//asset", "project1/%2e%2e/secret", "https://example.com/file", "project1\\secret"])
def test_artifact_references_are_scoped_keys_not_fetch_urls(key):
    value = artifact()["artifact"]
    with pytest.raises(ValidationError):
        ArtifactRef.model_validate({**value, "key": key})


@pytest.mark.parametrize("mutation", [{"byte_size": True}, {"byte_size": "100"}, {"digest": "unknown"}, {"execute": "arbitrary.py"}])
def test_artifact_rejects_coercion_unknown_digests_and_executable_fields(mutation):
    with pytest.raises(ValidationError):
        ArtifactRef.model_validate({**artifact()["artifact"], **mutation})


def test_locators_frames_and_media_are_explicit_and_bounded():
    with pytest.raises(ValidationError): TimeSpan(start_ms=100, end_ms=20)
    with pytest.raises(ValidationError): TimeSpan(start_ms=False, end_ms=20)
    with pytest.raises(ValidationError): ImageRegion(x=0.8, y=0.0, width=0.3, height=1.0)
    with pytest.raises(ValidationError): ImageRegion(x=float("nan"), y=0.0, width=0.3, height=1.0)
    value = artifact("spatial")
    del value["frame"]
    with pytest.raises(ValidationError, match="coordinate frame"): ArtifactPart.model_validate(value)
    value = artifact()
    value["artifact"]["media_type"] = "text/plain"
    with pytest.raises(ValidationError, match="media type"): ArtifactPart.model_validate(value)
    with pytest.raises(ValidationError): ArtifactPart.model_validate({**artifact(), "locator": {"kind": "time_span", "start_ms": 0, "end_ms": 10}})


def test_contracts_are_frozen_nested_values_and_revalidated_at_boundaries():
    value = record()
    with pytest.raises(ValidationError): value.partition = "sealed"
    assert isinstance(value.parts, tuple) and isinstance(value.group_ids, tuple)
    invalid = value.model_copy(update={"parts": (TextPart(id="target", role="target", text="No input"),)})
    with pytest.raises(ValidationError): DataRecord.model_validate(invalid)
    with pytest.raises(ValidationError): DataRecord.model_validate({**value.model_dump(), "production_approved": True})


def test_learner_projection_excludes_targets_references_and_annotations():
    value = record().model_dump(mode="json")
    value["parts"].extend([{"kind": "text", "id": "oracle", "role": "reference", "text": "Private oracle answer"},
                           {"kind": "text", "id": "label", "role": "annotation", "text": "Hidden grading annotation"}])
    visible = DataRecord.model_validate(value).learner_inputs()
    assert [p.id for p in visible] == ["input"]
    assert "Private" not in str(visible) and "authored target" not in str(visible)


def test_legacy_bridge_preserves_unicode_labels_without_turning_them_into_path_identifiers():
    raw = {"id": "legacy1", "input": "An authored input", "target": "An authored target", "category": "नियम exceptions", "group": "original source group / 01", "split": "development"}
    adapted = adapt_legacy_row("project1", digest("r"), raw)
    assert adapted.coverage == (raw["category"],)
    assert adapted.group_ids == adapt_legacy_row("project1", digest("r"), raw).group_ids
    assert raw["group"] == "original source group / 01"


def composition_data():
    left = record("Video", artifact("video"))
    right = DataRecord.model_validate({**record("Audio & Speech", artifact("audio")).model_dump(), "id": "audio1"})
    return {"project_id": "project1", "partition": "development", "requirement_digest": left.requirement_digest,
        "records": [left.model_dump(mode="json"), right.model_dump(mode="json")],
        "links": [{"id": "sync1", "source": {"record_id": left.id, "record_digest": left.fingerprint, "part_id": "asset"},
            "target": {"record_id": right.id, "record_digest": right.fingerprint, "part_id": "asset"}, "relation": "temporal_alignment"}],
        "evaluation_plan": EvaluationPlan(id="alignment", version="1.0.0", purpose="capability_qualification", checks=[
            CheckSpec(key="av_sync", scope="composition", method="unavailable", evaluator=REF)]).model_dump(mode="json")}


def test_composition_pins_components_and_requires_its_own_evaluation():
    c = CompositionContract.model_validate(composition_data())
    assert CompositionContract.model_validate_json(c.model_dump_json()) == c
    assert c.evaluation_plan.checks[0].method == "unavailable"
    # Valid metadata does not assert that the audio/video are actually synchronized.
    data = composition_data()
    data["evaluation_plan"] = plan().model_dump(mode="json")
    with pytest.raises(ValidationError, match="composition evaluation"): CompositionContract.model_validate(data)


@pytest.mark.parametrize("mutation", ["digest", "part", "project", "partition", "disconnected"])
def test_composition_rejects_swapped_components_and_unbound_alignment(mutation):
    data = composition_data()
    if mutation == "digest": data["links"][0]["target"]["record_digest"] = digest("swapped bytes")
    if mutation == "part": data["links"][0]["target"]["part_id"] = "nonexistent"
    if mutation == "project": data["project_id"] = "otherproject"
    if mutation == "partition": data["partition"] = "sealed"
    if mutation == "disconnected":
        third = record().model_dump(mode="json")
        third["id"] = "unused"
        data["records"].append(third)
    with pytest.raises(ValidationError): CompositionContract.model_validate(data)


@pytest.mark.parametrize("answerability", ["answerable", "unanswerable", "clarification_required"])
def test_answerability_including_abstention_needs_a_pinned_oracle(answerability):
    data = dict(id="s1", project_id="project1", family="Language & Reasoning", requirement_digest=digest("r"), partition="development",
        group_ids=["g1"], legitimate_input_boundary="Only the supplied observable facts.", answerability=answerability, oracle=None)
    with pytest.raises(ValidationError, match="pinned oracle"): ScenarioSpec(**data)
    assert ScenarioSpec(**{**data, "oracle": REF}).answerability == answerability


def plan(optional=False):
    return EvaluationPlan(id="test-plan", version="1.0.0", purpose="capability_qualification", checks=[
        CheckSpec(key="correctness", scope="record", method="deterministic", evaluator=REF),
        CheckSpec(key="style", scope="record", method="human", evaluator=REF, mandatory=not optional)])


def finding(key="correctness", outcome="pass", **changes):
    return Finding(project_id="project1", subject_digest=record().fingerprint, check_key=key, evaluator=REF,
        outcome=outcome, reason_code="authored_test_result", **changes)


def decision(p, findings):
    return decide(p, findings, project_id="project1", subject_digest=record().fingerprint, partition="development")


def test_missing_or_empty_evaluation_never_passes():
    assert decision(plan(), []).missing_checks == ("correctness", "style")
    result = decision(plan(), [finding()])
    assert result.outcome == "unknown" and result.gate == "hold"


def test_evaluation_layers_and_subject_purpose_cannot_be_conflated():
    with pytest.raises(ValidationError, match="separate plans"):
        EvaluationPlan(id="mixed", version="1.0.0", purpose="capability_qualification", checks=[
            CheckSpec(key="row", scope="record", method="human", evaluator=REF),
            CheckSpec(key="dataset", scope="dataset", method="human", evaluator=REF)])
    with pytest.raises(ValueError, match="scopes differ"):
        decide(plan(), [], project_id="project1", subject_digest=record().fingerprint, partition="development", subject_scope="dataset")
    with pytest.raises(ValidationError):
        decide(plan(), [], project_id="project1", subject_digest=record().fingerprint, partition="anything")


@pytest.mark.parametrize("state", ["unknown", "error", "fail"])
def test_negative_evidence_is_not_averaged_away(state):
    result = decision(plan(), [finding(outcome=state), finding("style")])
    assert result.outcome == state and result.gate != "pass" and not result.capability_qualified
    if state == "fail": assert result.failed_mandatory == ("correctness",)


def test_even_all_checks_passing_does_not_grant_a_capability_or_release():
    result = decision(plan(), [finding(), finding("style")])
    assert result.gate == "pass" and not result.capability_qualified
    with pytest.raises(ValidationError): type(result).model_validate({**result.model_dump(), "capability_qualified": True})
    assert decision(plan(optional=True), [finding(), finding("style", "fail")]).gate == "hold"


@pytest.mark.parametrize("change", [{"project_id": "project2"}, {"subject_digest": digest("different artifact")},
    {"evaluator": REF.model_copy(update={"version": "2.0.0"})}, {"check_key": "undeclared"}])
def test_swapped_subject_project_evaluator_or_check_cannot_reuse_evidence(change):
    with pytest.raises(ValueError): decision(plan(), [finding().model_copy(update=change)])


def test_duplicate_findings_protected_evidence_and_unavailable_judges_fail_closed():
    with pytest.raises(ValueError, match="Duplicate"): decision(plan(), [finding(), finding()])
    foreign = ArtifactRef.model_validate(artifact(project="project2")["artifact"])
    with pytest.raises(ValueError, match="project/purpose"): decision(plan(), [finding(evidence=(foreign,))])
    p = EvaluationPlan(id="unavailable", version="1.0.0", purpose="fixture_mechanics", checks=[CheckSpec(key="correctness", scope="record", method="unavailable", evaluator=REF)])
    with pytest.raises(ValueError, match="unavailable"): decision(p, [finding()])
    assert decision(p, [finding(outcome="unknown")]).gate == "hold"


def test_catalog_and_schema_discovery_never_enable_family_execution(setup):
    app, client, service, pid = setup
    catalog = client.get("/api/harnesses").json()
    assert {f["family"] for f in catalog["families"]} == set(get_args(Family))
    assert sum(f["availability"] == "fixture_only" for f in catalog["families"]) == 1
    assert all(f['local_workflow_available'] and f['local_workflow_record_schema']=='semantic-record-v1' for f in catalog['families'])
    assert not any(f["capability_qualified"] for f in catalog["families"])
    assert client.post("/api/harnesses", json={"execute": "anything"}).status_code == 405
    assert client.get("/api/science/schemas").json()["data-record-v2"]["additionalProperties"] is False
    assert client.get(f"/api/projects/{pid}/science").json()["requirement"] is None


def test_creation_release_has_bound_typed_records_and_truthful_unknowns(setup):
    app, client, service, pid = setup
    spec, rid = admit(service, pid)
    assert spec["payload"]["science"]["record_schema"] == "data-record-v2"
    production(service, pid, rid)
    cp = finish(service, pid, rid)
    evidence = client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/scientific-evidence").json()
    assert len(evidence["records"]) == len(evidence["evaluations"]) == 9
    assert all(e["outcome"] == "unknown" and e["gate"] == "hold" and not e["capability_qualified"] for e in evidence["evaluations"])
    assert all(r["requirement_digest"] == spec["payload"]["science"]["requirement_digest"] for r in evidence["records"])
    manifest = client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/manifest").json()
    assert manifest["science"]["record_count"] == 9 and manifest["semantic_quality"] == "not_measured"
    assert len(client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export?format=json").json()["rows"]) == 9


def test_historical_spec_is_readable_but_needs_current_contract_before_new_work(setup):
    app, client, service, pid = setup
    spec = service.save_spec("demoowner", pid, spec_body())
    self_contained(service, "demoowner", pid)
    with app.state.sessions.begin() as session:
        old = session.get(SpecVersion, spec["id"])
        old.payload = {k: v for k, v in old.payload.items() if k != "science"}
        old.digest = digest(old.payload)
        old_digest = old.digest
    assert current(service, pid)["specs"][0]["id"] == spec["id"]
    with pytest.raises(DomainError, match="versions changed"):
        service.authorize_research("demoowner", pid, ResearchAuthorization(spec_id=spec["id"], spec_digest=old_digest, ceiling=10, fixture_only=True, rights_confirmed=True), "historical-spec")
    assert current(service, pid)["operations"] == []


def test_contract_change_stops_unstarted_work_without_provider_call(setup, monkeypatch):
    _, _, service, pid = setup
    admit(service, pid)
    op = current(service, pid)["operations"][0]
    monkeypatch.setattr(registry, "ENGINE_DIGEST", digest("new implementation"))
    result = service.work("demoowner", pid, op["id"])
    assert result["status"] == "canceled" and not result["provider_called"]
    assert current(service, pid)["budgets"][0]["reserved"] == 0


def test_contract_change_during_attempt_quarantines_output_and_keeps_real_fixture_charge(setup, monkeypatch):
    _, _, service, pid = setup
    admit(service, pid)
    class ChangedDuringCall(FixtureProvider):
        def invoke(self, request):
            monkeypatch.setattr(registry, "ENGINE_DIGEST", digest("changed while in flight"))
            return super().invoke(request)
    service.provider = ChangedDuringCall()
    result = service.work("demoowner", pid, current(service, pid)["operations"][0]["id"])
    assert result["status"] == "quarantined"
    assert current(service, pid)["budgets"][0]["spent"] == 3


@pytest.mark.parametrize("mutation", ["missing", "target", "verdict", "subject"])
def test_release_recomputes_evidence_and_rejects_validly_hashed_but_inconsistent_bundle(setup, mutation):
    app, _, service, pid = setup
    _, rid = admit(service, pid)
    production(service, pid, rid)
    while any(i["status"] == "queued" for i in current(service, pid)["operations"]):
        item = next(i for i in current(service, pid)["operations"] if i["status"] == "queued")
        service.work("demoowner", pid, item["id"])
    with app.state.sessions.begin() as session:
        item = session.scalar(select(WorkItem).where(WorkItem.workflow_id == rid, WorkItem.phase == "production").order_by(WorkItem.offset))
        content = deepcopy(service.artifacts.read(pid, item.artifact_key, item.artifact_digest))
        if mutation == "missing": del content["science"]
        if mutation == "target": content["science"]["records"][0]["parts"][1]["text"] = "Swapped target"
        if mutation == "verdict": content["science"]["evaluations"][0]["outcome"] = "pass"
        if mutation == "subject": content["science"]["evaluations"][0]["subject_digest"] = digest("another subject")
        item.artifact_key, item.artifact_digest = service.artifacts.put(pid, content)
    with pytest.raises(DomainError, match="evidence"):
        run = current(service, pid)["workflows"][0]
        service.release_fixture("demoowner", pid, rid, run["revision"])
    with app.state.sessions() as session:
        assert not session.scalar(select(Checkpoint.id).where(Checkpoint.project_id == pid))


def test_project_contract_access_respects_same_account_membership(setup):
    app, client, service, pid = setup
    with app.state.sessions.begin() as session:
        session.execute(delete(Membership).where(Membership.project_id == pid))
    assert client.get(f"/api/projects/{pid}/science").status_code == 404
    with pytest.raises(DomainError): service.overview("demoowner", pid)


def test_evidence_access_checks_owner_and_checkpoint_project(setup):
    app, client, service, pid = setup
    _, rid = admit(service, pid)
    production(service, pid, rid)
    cp = finish(service, pid, rid)
    other = client.post("/api/projects", json={"title": "Other project", "goal": "A separately isolated authored test project.", "mode": "create"}).json()["id"]
    assert client.get(f"/api/projects/{other}/checkpoints/{cp['id']}/scientific-evidence").status_code == 404
    with app.state.sessions.begin() as session:
        session.get(Membership, (pid, "demoowner")).role = "viewer"
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/scientific-evidence").status_code == 403


def test_protected_rows_and_findings_never_enter_review_evidence(setup):
    app, client, service, pid = setup
    rows = [{"id": "dev", "input": "Visible development input", "target": "Visible target", "category": "test", "group": "g1", "split": "development", "quarantined": False},
            {"id": "hidden", "input": "PROTECTED_INPUT", "target": "PROTECTED_TARGET", "category": "test", "group": "g2", "split": "sealed", "quarantined": False}]
    science = fixture_science(pid, digest("requirements"), rows)
    key, checksum = service.artifacts.put(pid, {"rows": rows, "science": science})
    with app.state.sessions.begin() as session:
        cp = Checkpoint(project_id=pid, sequence=1, digest=checksum, artifact_key=key, row_count=2)
        session.add(cp)
        session.flush()
        cid = cp.id
    result = client.get(f"/api/projects/{pid}/checkpoints/{cid}/scientific-evidence")
    assert result.status_code == 200
    assert len(result.json()["records"]) == len(result.json()["evaluations"]) == 1
    assert "PROTECTED" not in result.text and '"id":"hidden"' not in result.text
