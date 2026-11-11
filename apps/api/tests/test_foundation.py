import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from magnetron.api import create_app
from magnetron.artifacts import LocalArtifacts, digest
from magnetron.db import Account, Membership, Outbox, Principal
from magnetron.improvement import check_candidate, fixture_rows, materialize, sample
from magnetron.tracking import MlflowProjection, project_pending
from magnetron.context_contracts import PlanInput, FreezeContext

@pytest.fixture
def env(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'state.db'}", tmp_path / "artifacts", True)
    with TestClient(app) as client:
        projects = client.get("/api/projects").json()
        pid = next(p["id"] for p in projects if p["mode"] == "improve")
        cp = client.post(f"/api/projects/{pid}/fixture-checkpoint").json()
        plan = app.state.context.save_plan('demoowner', pid, PlanInput(expected_sequence=0, mode='self_contained', rationale='Authored mechanical fixtures require no external factual context.', needs=[], jurisdiction='Fictional fixture', as_of='2026-11-07', max_age_hours=24))
        app.state.context.freeze('demoowner', pid, FreezeContext(plan_id=plan['id'], expected_snapshot_sequence=0))
        yield app, client, pid, cp

def diagnose(client, pid, cp):
    response = client.post(f"/api/projects/{pid}/improvements", json={"checkpoint_id": cp["id"], "rights_confirmed": True, "objective": "Improve policy grounding without losing category coverage."})
    assert response.status_code == 201, response.text
    return response.json()

def reviewed(client, pid, run, decision="accept"):
    for change in run["changes"]:
        response = client.post(f"/api/projects/{pid}/improvements/{run['id']}/decisions", json={"expected_revision": run["revision"], "change_id": change["id"], "decision": decision})
        assert response.status_code == 200, response.text
        run = response.json()
    return run

def checked(client, pid, run):
    response = client.post(f"/api/projects/{pid}/improvements/{run['id']}/checks", json={"expected_revision": run["revision"]})
    assert response.status_code == 200, response.text
    return response.json()

def release(client, pid, run, key="fixture-release-1", **overrides):
    body = {"expected_revision": run["revision"], "expected_head": run["base_id"], "plan_digest": run["digest"], "rights_confirmed": True, "fixture_only": True, "confirm_new_checkpoint": True, **overrides}
    return client.post(f"/api/projects/{pid}/improvements/{run['id']}/fixture-release", json=body, headers={"Idempotency-Key": key})

def test_checkpoint_to_new_checkpoint_with_history_and_idempotency(env):
    app, client, pid, cp = env
    original = app.state.artifacts.read(pid, cp["artifact_key"], cp["digest"])
    run = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp)))
    assert run["checks"]["mechanical_pass"] and not run["checks"]["production_eligible"]
    response = release(client, pid, run)
    assert response.status_code == 201, response.text
    new = response.json()
    assert new["sequence"] == 2 and new["parent_id"] == cp["id"]
    assert release(client, pid, run).json()["id"] == new["id"]
    assert release(client, pid, run, plan_digest="tampered").status_code == 409
    assert app.state.artifacts.read(pid, cp["artifact_key"], cp["digest"]) == original
    exported = client.get(f"/api/projects/{pid}/checkpoints/{new['id']}/export").json()
    assert len(exported["rows"]) == 7 and exported["evidence_class"] == "authored_fixture_not_qualified"
    assert "R003" not in {r["id"] for r in exported["rows"]}
    assert "R006" not in {r["id"] for r in exported["rows"]}
    assert next(r for r in exported["rows"] if r["id"] == "R008") == original["rows"][-1]

def test_same_account_has_many_isolated_projects(env):
    _, client, pid, cp = env
    other = client.post("/api/projects", json={"title": "Independent project", "goal": "A separate private dataset with independent feedback.", "mode": "improve"}).json()
    assert other["id"] != pid
    assert len(client.get("/api/projects").json()) == 3
    assert client.get(f"/api/projects/{other['id']}").json()["checkpoints"] == []
    assert client.get(f"/api/projects/{other['id']}/checkpoints/{cp['id']}/rows").status_code == 404
    assert client.post(f"/api/projects/{other['id']}/improvements", json={"checkpoint_id": cp["id"], "rights_confirmed": True, "objective": "Try a forbidden cross-project checkpoint."}).status_code == 404

@pytest.mark.parametrize("same_account", [True, False])
def test_project_membership_is_required_even_with_account_access(env, same_account):
    app, client, pid, cp = env
    with app.state.sessions() as session:
        if not same_account:
            session.add(Account(id="otheraccount", name="Other")); session.flush()
        session.add(Principal(id="stranger", account_id="demoaccount" if same_account else "otheraccount", issuer="fixture", subject="stranger")); session.commit()
    app.dependency_overrides[app.state.identity_dependency] = lambda: "stranger"
    assert client.get("/api/projects").json() == []
    assert client.get(f"/api/projects/{pid}").status_code == 404
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export").status_code == 404

@pytest.mark.parametrize("role", ["viewer", "reviewer"])
def test_roles_cannot_apply_or_export(env, role):
    app, client, pid, cp = env
    run = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp)))
    with app.state.sessions() as session:
        session.get(Membership, (pid, "demoowner")).role = role; session.commit()
    assert release(client, pid, run).status_code == 403
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export").status_code == 403
    if role == "viewer":
        assert client.post(f"/api/projects/{pid}/improvements", json={"checkpoint_id": cp["id"], "rights_confirmed": True, "objective": "Forbidden editing request by a viewer."}).status_code == 403

def test_stale_row_review_rejected(env):
    _, client, pid, cp = env
    run = diagnose(client, pid, cp)
    body = {"expected_revision": run["revision"], "change_id": "C1", "decision": "accept"}
    url = f"/api/projects/{pid}/improvements/{run['id']}/decisions"
    assert client.post(url, json=body).status_code == 200
    assert client.post(url, json=body).status_code == 409

def test_competing_checkpoint_blocks_stale_plan(env):
    _, client, pid, cp = env
    a = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp)))
    b = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp)))
    assert release(client, pid, a, "first-writer").status_code == 201
    assert release(client, pid, b, "second-writer").status_code == 409

def test_rejecting_defect_fix_holds_candidate(env):
    _, client, pid, cp = env
    run = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp), "reject"))
    assert run["status"] == "held" and not run["checks"]["mechanical_pass"]
    assert release(client, pid, run).status_code == 409

def test_missing_rights_and_extra_authority_fields_rejected(env):
    _, client, pid, cp = env
    body = {"checkpoint_id": cp["id"], "objective": "An explicit dataset improvement objective."}
    assert client.post(f"/api/projects/{pid}/improvements", json=body).status_code == 422
    assert client.post(f"/api/projects/{pid}/improvements", json={**body, "rights_confirmed": True, "role": "owner"}).status_code == 422

def test_pending_decisions_and_forged_digest_rejected(env):
    _, client, pid, cp = env
    run = diagnose(client, pid, cp)
    assert client.post(f"/api/projects/{pid}/improvements/{run['id']}/checks", json={"expected_revision": run["revision"]}).status_code == 422
    run = checked(client, pid, reviewed(client, pid, run))
    assert release(client, pid, run, plan_digest="forged").status_code == 409

def test_changing_feedback_invalidates_checks(env):
    _, client, pid, cp = env
    run = checked(client, pid, reviewed(client, pid, diagnose(client, pid, cp)))
    run = client.post(f"/api/projects/{pid}/improvements/{run['id']}/decisions", json={"expected_revision": run["revision"], "change_id": "C1", "decision": "reject"}).json()
    assert run["checks"] is None
    assert release(client, pid, run).status_code == 409

def test_corrupt_artifact_blocks_diagnosis(env):
    app, client, pid, cp = env
    app.state.artifacts.path(pid, cp["artifact_key"]).write_bytes(b"corrupt test bytes")
    assert client.post(f"/api/projects/{pid}/improvements", json={"checkpoint_id": cp["id"], "rights_confirmed": True, "objective": "Do not use a corrupted checkpoint."}).status_code == 409

def test_artifact_scope_and_traversal(tmp_path):
    store = LocalArtifacts(tmp_path)
    key, checksum = store.put("projecta", {"rows": []})
    with pytest.raises(ValueError): store.read("projectb", key, checksum)
    with pytest.raises(ValueError): store.path("projecta", "projecta/../../outside")

def test_sampling_protected_groups_and_determinism():
    rows = fixture_rows()
    rows.append({**rows[-1], "id": "leaked", "split": "development"})
    chosen = sample(rows, 500)
    assert "R007" not in chosen and "R008" not in chosen and "leaked" not in chosen
    assert len(chosen) == 5 and len(sample(rows, 2)) == 2
    assert chosen == sample(list(reversed(rows)), 500)

def test_ten_thousand_row_selection_has_cap_and_slice_coverage():
    rows = [{**fixture_rows()[0], "id": f"R{i}", "group": f"g{i}", "category": f"category{i % 20}"} for i in range(10000)]
    ids = sample(rows, 500)
    assert len(ids) == 500
    selected = [r for r in rows if r["id"] in set(ids)]
    assert len({r["group"] for r in selected}) == 500
    assert len({r["category"] for r in selected}) == 20

def test_unknown_model_and_live_approval_inputs_are_not_accepted(env):
    _, client, pid, cp = env
    assert client.post(f"/api/projects/{pid}/improvements", json={"checkpoint_id": cp["id"], "rights_confirmed": True, "objective": "A valid improvement objective.", "model": "any", "budget": 50}).status_code == 422

def test_migration_on_local_sqlite(tmp_path, monkeypatch):
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine, inspect
    path = tmp_path / "migration.db"
    monkeypatch.setenv("MAGNETRON_DATABASE_URL", f"sqlite:///{path}")
    command.upgrade(Config("alembic.ini"), "head")
    assert {"projects", "checkpoints", "improvements", "outbox", "commands"}.issubset(inspect(create_engine(f"sqlite:///{path}")).get_table_names())
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    from magnetron.db import Base
    with create_engine(f"sqlite:///{path}").connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []

@pytest.mark.parametrize("field,value", [("group", "new-group"), ("split", "qualification"), ("id", "changed")])
def test_repairs_cannot_reassign_identity_or_split(field, value):
    rows = fixture_rows()
    with pytest.raises(ValueError): materialize(rows, [{"kind": "update", "decision": "accept", "row_id": "R001", "before_digest": digest(rows[0]), "after": {**rows[0], field: value}}])

def test_protected_row_and_stale_precondition_rejected():
    rows = fixture_rows()
    for row, checksum in [(rows[-1], digest(rows[-1])), (rows[0], "stale")]:
        with pytest.raises(ValueError): materialize(rows, [{"kind": "remove", "decision": "accept", "row_id": row["id"], "before_digest": checksum}])

def test_category_loss_is_a_hold():
    rows = fixture_rows()
    after = [r for r in rows if r["category"] != "Escalation"]
    assert "Escalation" in check_candidate(rows, after)["lost_categories"]

def test_tracking_outage_does_not_erase_canonical_events(env):
    app, client, pid, cp = env
    diagnose(client, pid, cp)
    class Broken:
        def send(self, _): raise RuntimeError("fixture outage")
    with pytest.raises(RuntimeError): project_pending(app.state.sessions, Broken(), pid)
    assert all(not e["projected"] for e in client.get(f"/api/projects/{pid}").json()["tracking"])

def test_actual_local_mlflow_projection_is_private_and_replayable(env, tmp_path):
    app, client, pid, cp = env
    diagnose(client, pid, cp)
    sink = MlflowProjection("sqlite:///" + (tmp_path / "mlflow.db").as_posix())
    assert project_pending(app.state.sessions, sink, pid) == 4
    assert project_pending(app.state.sessions, sink, pid) == 0
    experiment = sink.client.get_experiment_by_name(f"magnetron-project-{pid}")
    runs = sink.client.search_runs([experiment.experiment_id])
    assert len(runs) == 4
    serialized = str([(r.data.params, r.data.tags, r.data.metrics) for r in runs])
    assert "refund" not in serialized and "Your refund is approved" not in serialized
    with app.state.sessions() as session:
        event = session.scalar(select(Outbox).where(Outbox.project_id == pid))
        sink.send(event)
    assert len(sink.client.search_runs([experiment.experiment_id])) == 4

def test_remote_tracking_rejected():
    with pytest.raises(ValueError): MlflowProjection("https://example.com")

def test_local_identity_cannot_use_postgres_or_ambient_cloud_database(tmp_path):
    with pytest.raises(ValueError): create_app("postgresql+psycopg://localhost/not_connected", tmp_path / "blocked", True)

def test_live_mode_fails_closed_and_origin_rejected(env, tmp_path):
    _, client, _, _ = env
    assert client.get("/api/projects", headers={"Origin": "https://evil.example"}).status_code == 403
    app = create_app(f"sqlite:///{tmp_path / 'closed.db'}", tmp_path / "closed", False)
    with TestClient(app) as closed:
        assert closed.get("/api/projects").status_code == 503
