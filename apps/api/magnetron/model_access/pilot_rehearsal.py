"""Run the private worker against authored cases in a disposable local workspace."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from fastapi.testclient import TestClient

from ..api import create_app
from ..dispatch import create_worker_app
from ..money import MoneyLedger
from .local_pilot import ARMS, LocalModelPilot, ModelPilotStep


class RehearsalWorkerIdentity:
    def verify(self, token):
        if token != "local-worker-rehearsal":
            raise ValueError("Local rehearsal identity mismatch")


def rehearse(root: Path) -> dict:
    app = create_app(f"sqlite:///{root / 'pilot.db'}", root / "artifacts", True)
    with app.state.sessions() as session:
        engine = session.get_bind()
    try:
        return run_worker(app)
    finally:
        engine.dispose()


def run_worker(app) -> dict:
    actor = "demoowner"
    with TestClient(app) as client:
        project = client.post("/api/projects", json={
            "title": "Authored OpenRouter rehearsal",
            "goal": "Rehearse a pinned model experiment with local authored cases.",
            "mode": "create",
        })
        project.raise_for_status()
        pid = project.json()["id"]
        sessions = app.state.sessions
        pilot = LocalModelPilot(sessions, app.state.artifacts)
        ledger = MoneyLedger(sessions)
        worker = create_worker_app(app.state.creation, RehearsalWorkerIdentity(), local_model_pilot=pilot)
        attempts = []
        with TestClient(worker, headers={"Authorization": "Bearer local-worker-rehearsal"}) as private:
            for case in pilot.plan.cases:
                for arm in ARMS:
                    attempt = pilot.prepare(pid, case.id, arm)
                    grant = ledger.authorize(
                        actor, pid, binding_digest=attempt.binding_digest, currency="USD",
                        ceiling_micros=attempt.minimum_micros, expires_at=int(time.time()) + 300,
                    )
                    body = ModelPilotStep(
                        project_id=pid, principal_id=actor, plan_digest=pilot.plan_digest,
                        case_id=case.id, arm=arm, grant_id=grant,
                    )
                    response = private.post("/internal/model-pilot-step", json=body.model_dump(mode="json"))
                    response.raise_for_status()
                    result = response.json()
                    if not result.get("fixture_check_passed"):
                        raise RuntimeError(f"Fixture rehearsal stopped at {case.id}/{arm}: {result['status']}")
                    attempts.append(result)
    return {
        "status": "mock_rehearsed", "plan_digest": pilot.plan_digest, "live_inference_calls": 0,
        "mock_receipts_captured": len(attempts),
        "fixture_checks_passed": sum(item["fixture_check_passed"] for item in attempts),
        "reported_mock_cost_micros": sum(item["reported_cost_micros"] for item in attempts),
        "proposed_reservation_micros_by_arm": pilot.cost_by_arm,
        "proposed_total_reservation_micros": pilot.total_exposure_micros,
        "proposed_ceiling_micros": pilot.plan.ceiling_micros,
    }


if __name__ == "__main__":
    with TemporaryDirectory(prefix="magnetron-model-rehearsal-") as directory:
        print(json.dumps(rehearse(Path(directory)), indent=2))
