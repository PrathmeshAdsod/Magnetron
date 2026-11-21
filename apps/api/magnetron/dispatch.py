"""One-shot durable dispatch; network I/O is outside business transactions."""
import time
from sqlalchemy import select, update
from .cloud_adapters import DispatchEnvelope
from .db import Outbox, uid
from .execution_models import Budget, WorkItem
from .platform_models import Delivery
from .scope import DomainError, project_scope


class Dispatcher:
    def __init__(self, sessions, queue): self.sessions, self.queue = sessions, queue

    def _envelope(self, delivery, actor):
        return DispatchEnvelope(project_id=delivery.project_id, operation_id=delivery.operation_id, principal_id=actor,
            delivery_id=delivery.id, generation=delivery.generation)

    def step(self, actor, pid):
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            for event in session.scalars(select(Outbox).where(Outbox.project_id == pid, Outbox.kind == "FixtureWorkRequested")):
                if session.scalar(select(Delivery.id).where(Delivery.event_id == event.id)): continue
                item = session.scalar(select(WorkItem).where(WorkItem.id == event.payload.get("operation_id"), WorkItem.project_id == pid))
                if item is None: raise DomainError(409, "Outbox operation scope is inconsistent")
                budget = session.get(Budget, item.budget_id)
                delivery = Delivery(project_id=pid, event_id=event.id, operation_id=item.id, envelope_digest="pending")
                session.add(delivery); session.flush()
                delivery.envelope_digest = self._envelope(delivery, budget.authorized_by).fingerprint
            delivery = session.scalar(select(Delivery).where(Delivery.project_id == pid, Delivery.state == "pending").order_by(Delivery.id).limit(1))
            if delivery is None: return {"status": "idle", "queue_called": False}
            item = session.get(WorkItem, delivery.operation_id)
            if item.status != "queued":
                delivery.state = "complete"
                return {"status": "operation_already_claimed", "queue_called": False}
            budget = session.get(Budget, item.budget_id)
            envelope = self._envelope(delivery, budget.authorized_by)
            token = uid()
            if session.execute(update(Delivery).where(Delivery.id == delivery.id, Delivery.state == "pending").values(
                state="sending", lease_token=token, lease_until=int(time.time()) + 60, attempts=Delivery.attempts + 1)).rowcount != 1:
                return {"status": "already_claimed", "queue_called": False}
        try:
            remote = self.queue.enqueue(envelope)
        except Exception:
            with self.sessions.begin() as session:
                project_scope(session, actor, pid, owner=True)
                session.execute(update(Delivery).where(Delivery.id == envelope.delivery_id, Delivery.lease_token == token).values(state="unknown"))
            return {"status": "unknown", "queue_called": True, "automatic_retry": False}
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True)
            if session.execute(update(Delivery).where(Delivery.id == envelope.delivery_id, Delivery.lease_token == token, Delivery.state == "sending").values(
                state="delivered", remote_name=remote, lease_token=None, lease_until=None)).rowcount != 1:
                raise DomainError(409, "Dispatch lease changed; reconcile the remote task")
        return {"status": "delivered", "queue_called": True}

    def recover_expired(self, actor, pid):
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            changed = session.execute(update(Delivery).where(Delivery.project_id == pid, Delivery.state == "sending", Delivery.lease_until < int(time.time())).values(state="unknown")).rowcount
            return {"unknown_deliveries": changed, "automatic_retry": False}

    def reconcile(self, actor, pid, delivery_id):
        with self.sessions() as session:
            project_scope(session, actor, pid, owner=True)
            delivery = session.scalar(select(Delivery).where(Delivery.id == delivery_id, Delivery.project_id == pid))
            if delivery is None or delivery.state != "unknown": raise DomainError(409, "Only unknown deliveries need reconciliation")
            item = session.get(WorkItem, delivery.operation_id)
            envelope = self._envelope(delivery, session.get(Budget, item.budget_id).authorized_by)
        # NotFound remains unknown: a task may have executed and disappeared.
        remote = self.queue.inspect(envelope)
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True)
            session.execute(update(Delivery).where(Delivery.id == delivery_id, Delivery.state == "unknown").values(state="delivered", remote_name=remote))
        return {"status": "delivered"}


def create_worker_app(service, verifier, *, local_model_pilot=None):
    from fastapi import FastAPI, Header, HTTPException
    from .model_access.local_pilot import ModelPilotStep
    app = FastAPI(title="Magnetron private execution worker")
    from fastapi.responses import JSONResponse
    @app.exception_handler(DomainError)
    async def domain_error(_request,error):
        return JSONResponse(status_code=error.status,content={"detail":error.message})

    def require_worker(authorization):
        if verifier is None: raise HTTPException(503, "Worker identity is not configured")
        try:
            if not authorization or not authorization.startswith("Bearer "): raise ValueError()
            verifier.verify(authorization[7:])
        except Exception: raise HTTPException(401, "Worker identity rejected") from None

    @app.post("/internal/creation-step")
    def work(body: DispatchEnvelope, authorization: str | None = Header(default=None)):
        require_worker(authorization)
        with service.sessions() as session:
            project_scope(session, body.principal_id, body.project_id, owner=True)
            delivery = session.scalar(select(Delivery).where(Delivery.id == body.delivery_id, Delivery.project_id == body.project_id))
            if delivery is None or delivery.envelope_digest != body.fingerprint or delivery.operation_id != body.operation_id:
                raise HTTPException(409, "Worker envelope differs from canonical dispatch")
        try: return service.work(body.principal_id, body.project_id, body.operation_id)
        except DomainError as error: raise HTTPException(error.status, error.message) from None

    if local_model_pilot is not None:
        @app.post("/internal/model-pilot-step")
        def model_pilot_step(body: ModelPilotStep, authorization: str | None = Header(default=None)):
            require_worker(authorization)
            return local_model_pilot.step(body)

    return app
