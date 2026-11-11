from fastapi import APIRouter, Depends, Header
from .execution_contracts import DirectionAcceptance, ProductionAuthorization, ResearchAuthorization, SpecInput, WorkerStep, WorkflowRevision

def execution_routes(service, identity):
    router = APIRouter(prefix="/api/projects/{pid}/creation", tags=["Fixture creation foundation"])

    @router.get("")
    def overview(pid: str, who=Depends(identity)):
        return service.overview(who, pid)

    @router.post("/specs", status_code=201)
    def save_spec(pid: str, body: SpecInput, who=Depends(identity)):
        return service.save_spec(who, pid, body)

    @router.post("/research-authorizations", status_code=201)
    def research(pid: str, body: ResearchAuthorization, idempotency_key: str = Header(min_length=8, max_length=100), who=Depends(identity)):
        return service.authorize_research(who, pid, body, idempotency_key)

    @router.get("/{rid}/preview")
    def preview(pid: str, rid: str, who=Depends(identity)):
        return service.preview(who, pid, rid)

    @router.post("/{rid}/direction")
    def direction(pid: str, rid: str, body: DirectionAcceptance, who=Depends(identity)):
        return service.accept_direction(who, pid, rid, body)

    @router.post("/{rid}/production-authorizations", status_code=201)
    def production(pid: str, rid: str, body: ProductionAuthorization, idempotency_key: str = Header(min_length=8, max_length=100), who=Depends(identity)):
        return service.authorize_production(who, pid, rid, body, idempotency_key)

    @router.post("/{rid}/cancel")
    def cancel(pid: str, rid: str, body: WorkflowRevision, who=Depends(identity)):
        return service.cancel(who, pid, rid, body.expected_revision)

    @router.post("/{rid}/fixture-release", status_code=201)
    def release(pid: str, rid: str, body: WorkflowRevision, who=Depends(identity)):
        return service.release_fixture(who, pid, rid, body.expected_revision)

    @router.post("/development/worker-step")
    def worker_step(pid: str, body: WorkerStep, who=Depends(identity)):
        return service.work(who, pid, body.operation_id)

    @router.post("/development/recover-expired")
    def recover(pid: str, who=Depends(identity)):
        return service.recover_expired(who, pid)

    return router
