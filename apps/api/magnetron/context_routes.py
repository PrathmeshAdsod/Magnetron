from fastapi import APIRouter, Depends
from .context_contracts import DocumentInput, FreezeContext, OriginalDocumentInput, PlanInput, RetrievalInput, SearchAuthorization, SearchInput, SourceReview

def context_routes(service, identity):
    router = APIRouter(prefix="/api/projects/{pid}/context", tags=["Project context"])

    @router.get("")
    def overview(pid: str, actor=Depends(identity)): return service.overview(actor, pid)

    @router.post("/plans", status_code=201)
    def plan(pid: str, body: PlanInput, actor=Depends(identity)): return service.save_plan(actor, pid, body)

    @router.post("/documents", status_code=201)
    def document(pid: str, body: DocumentInput, actor=Depends(identity)): return service.add_document(actor, pid, body)

    @router.post('/original-documents',status_code=201)
    def original(pid:str,body:OriginalDocumentInput,actor=Depends(identity)): return service.add_original(actor,pid,body)

    @router.get("/sources/{sid}")
    def source(pid: str, sid: str, actor=Depends(identity)): return service.source(actor, pid, sid)

    @router.post("/sources/{sid}/review")
    def review(pid: str, sid: str, body: SourceReview, actor=Depends(identity)): return service.review(actor, pid, sid, body)

    @router.post("/snapshots", status_code=201)
    def freeze(pid: str, body: FreezeContext, actor=Depends(identity)): return service.freeze(actor, pid, body)

    @router.post("/retrieve")
    def retrieve(pid: str, body: RetrievalInput, actor=Depends(identity)): return service.retrieve(actor, pid, body)

    @router.post("/search-authorizations", status_code=201)
    def authorize(pid: str, body: SearchAuthorization, actor=Depends(identity)): return service.authorize_search(actor, pid, body)

    @router.post("/searches", status_code=201)
    def search(pid: str, body: SearchInput, actor=Depends(identity)): return service.queue_search(actor, pid, body)

    @router.post("/search-authorizations/{gid}/revoke")
    def revoke(pid: str, gid: str, actor=Depends(identity)): return service.revoke_search(actor, pid, gid)

    @router.post("/development/recover-searches")
    def recover(pid: str, actor=Depends(identity)): return service.recover_searches(actor, pid)

    @router.post("/development/searches/{jid}/step")
    def work(pid: str, jid: str, actor=Depends(identity)): return service.work_search(actor, pid, jid)

    return router
