"""Optional local MLflow projection. Not an authorization or release controller."""
import argparse
from pathlib import Path
from sqlalchemy import select
from .db import Outbox, database

ALLOWED = {"run_id", "checkpoint_digest", "plan_digest", "row_count", "sample_count", "export_rows", "mechanical_pass", "evidence_class", "workflow_id", "operation_id", "spec_digest", "preview_digest", "policy_digest", "quantity", "cost_units", "status", "version", "context_digest", "snapshot_id", "source_id", "source_digest", "grant_id", "record_id", "record_digest", "kind", "runtime_pack_digest"}

class MlflowProjection:
    def __init__(self, uri):
        # No remote tracking or customer data transfer in this increment.
        if not uri.startswith("sqlite:///") or "?" in uri:
            raise ValueError("Only an explicitly selected local SQLite MLflow store is enabled")
        from mlflow import MlflowClient
        self.client = MlflowClient(tracking_uri=uri)

    def send(self, event):
        payload = {k: v for k, v in event.payload.items() if k in ALLOWED}
        name = f"magnetron-project-{event.project_id}"
        experiment = self.client.get_experiment_by_name(name)
        experiment_id = experiment.experiment_id if experiment else self.client.create_experiment(name)
        matches = self.client.search_runs([experiment_id], filter_string=f"tags.magnetron_event_id = '{event.id}'")
        run_id = matches[0].info.run_id if matches else self.client.create_run(experiment_id, tags={"magnetron_event_id": event.id, "project_id": event.project_id, "phase": event.kind, "evidence_class": payload.get("evidence_class", "fixture_mechanics")}).info.run_id
        for key, value in payload.items():
            if isinstance(value, (int, float)):
                self.client.log_metric(run_id, key, value)
            else:
                self.client.log_param(run_id, key, str(value))
        self.client.set_terminated(run_id)
        return run_id

def project_pending(sessions, sink, project_id):
    # Canonical event commits first. An outage leaves retryable pending events.
    count = 0
    with sessions() as session:
        events = session.scalars(select(Outbox).where(Outbox.project_id == project_id, Outbox.projected.is_(False))).all()
        for event in events:
            sink.send(event)
            event.projected = True
            session.commit()
            count += 1
    return count

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--store", default="../../.local/mlflow.db")
    args = parser.parse_args()
    engine, sessions = database()
    if engine.dialect.name != "sqlite":
        raise ValueError("This local projection command cannot access a remote business database")
    store = Path(args.store).resolve()
    store.parent.mkdir(parents=True, exist_ok=True)
    print(f"Projected {project_pending(sessions, MlflowProjection('sqlite:///' + store.as_posix()), args.project)} metadata-only events locally.")
