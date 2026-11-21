import time

from fastapi.testclient import TestClient
from sqlalchemy import select

from magnetron.dispatch import create_worker_app
from magnetron.model_access.local_pilot import LocalModelPilot, exact_json_answer
from magnetron.model_access.pilot_rehearsal import RehearsalWorkerIdentity, rehearse
from magnetron.model_access.registry import candidate_pool
from magnetron.money import MoneyLedger
from magnetron.platform_models import MoneyAttempt, MoneyGrant
from test_execution import setup


def test_model_pool_is_current_and_grouped_without_granting_access():
    pool = candidate_pool()
    candidates = pool["candidates"]
    assert pool["captured_on"] == "2026-11-22"
    assert len({entry["canonical_slug_reported"] for entry in candidates}) == 20
    assert len({entry["task_group"] for entry in candidates}) == 4
    assert all(not entry["enabled"] and entry["downstream_training_terms"] == "unknown" for entry in candidates)


def test_private_worker_rejects_bad_authority_and_settles_one_mock_attempt(setup):
    app, customer, creation, pid = setup
    sessions = app.state.sessions
    pilot = LocalModelPilot(sessions, app.state.artifacts)
    attempt = pilot.prepare(pid, "p01", "economy")
    grant = MoneyLedger(sessions).authorize(
        "demoowner", pid, binding_digest=attempt.binding_digest, currency="USD",
        ceiling_micros=attempt.minimum_micros, expires_at=int(time.time()) + 60,
    )
    body = dict(project_id=pid, principal_id="demoowner", plan_digest=pilot.plan_digest,
                case_id="p01", arm="economy", grant_id=grant)
    other = customer.post("/api/projects", json={
        "title": "Separate authorized project", "goal": "Verify that trial grants stay within one project.",
        "mode": "create",
    })
    other.raise_for_status()
    endpoint = "/internal/model-pilot-step"
    assert customer.post(endpoint, json=body).status_code == 404
    identity = RehearsalWorkerIdentity()
    with TestClient(create_worker_app(creation, identity)) as default_worker:
        assert default_worker.post(endpoint, json=body).status_code == 404
    with TestClient(create_worker_app(creation, identity, local_model_pilot=pilot)) as worker:
        assert worker.post(endpoint, json=body).status_code == 401
        worker.headers["Authorization"] = "Bearer local-worker-rehearsal"
        assert worker.post(endpoint, json={**body, "principal_id": "unmapped"}).status_code == 401
        assert worker.post(endpoint, json={**body, "plan_digest": "0" * 64}).status_code == 409
        assert worker.post(endpoint, json={**body, "arm": "control"}).status_code == 409
        assert worker.post(endpoint, json={**body, "project_id": other.json()["id"]}).status_code == 409
        assert worker.post(endpoint, json={**body, "input": "unreviewed"}).status_code == 422
        response = worker.post(endpoint, json=body)
        assert response.status_code == 200
        result = response.json()
        assert result["fixture_check_passed"] and result["live_inference_calls"] == 0
        assert result["observed_model"] == "magnetron-fixture/economy"
        assert result["status"] == "captured_unqualified"
        assert worker.post(endpoint, json=body).json()["provider_called"] is False
    with sessions() as session:
        money = session.get(MoneyGrant, grant)
        assert (money.attempts_admitted, money.spent_micros, money.reserved_micros) == (1, 0, 0)
        assert session.scalars(select(MoneyAttempt.id)).all() == [attempt.request.operation_id]


def test_full_openrouter_rehearsal_executes_both_arms_and_checks_bounded_exposure(tmp_path):
    result = rehearse(tmp_path)
    assert result["mock_receipts_captured"] == result["fixture_checks_passed"] == 26
    assert result["live_inference_calls"] == result["reported_mock_cost_micros"] == 0
    assert result["proposed_reservation_micros_by_arm"] == {"economy": 2204, "control": 25064}
    assert result["proposed_total_reservation_micros"] == 354_484 < result["proposed_ceiling_micros"]
    assert exact_json_answer('{"priority":"urgent"}', {"priority": "urgent"})
    assert not exact_json_answer('{"priority":"normal","priority":"urgent"}', {"priority": "urgent"})
