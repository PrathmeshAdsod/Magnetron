from fastapi import APIRouter,Depends,Header
from fastapi.responses import Response
from .artifacts import canonical
from .workbench_contracts import FixtureDataset,FreshLocalControls,GroundingReview,ImportDataset,LocalAssetUpload,SemanticAction,SemanticApproval,SemanticDecision,SemanticDiagnosis,SemanticRelease,TargetProposal


def workbench_routes(service,identity):
    router=APIRouter(prefix='/api/projects/{pid}/workbench',tags=['Local semantic/advanced workflows; unqualified'])
    @router.get('')
    def overview(pid:str,who=Depends(identity)): return service.overview(who,pid)
    @router.post('/fixtures',status_code=201)
    def fixtures(pid:str,body:FixtureDataset,who=Depends(identity)): return service.fixture(who,pid,body)
    @router.post('/imports',status_code=201)
    def imported(pid:str,body:ImportDataset,who=Depends(identity)): return service.import_dataset(who,pid,body)
    @router.post('/assets',status_code=201)
    def upload(pid:str,body:LocalAssetUpload,who=Depends(identity)): return service.upload_asset(who,pid,body)
    @router.post('/fresh-local-controls',status_code=201)
    def fresh_controls(pid:str,body:FreshLocalControls,who=Depends(identity)): return service.fresh_controls(who,pid,body)
    @router.post('/source-annotations',status_code=201)
    def source_review(pid:str,body:GroundingReview,who=Depends(identity)): return service.source_review(who,pid,body)
    @router.get('/checkpoints/{cid}/records/{rid}/input-program')
    def input_program(pid:str,cid:str,rid:str,who=Depends(identity)): return service.input_program(who,pid,cid,rid)
    @router.get('/checkpoints/{cid}/records')
    def records(pid:str,cid:str,offset:int=0,limit:int=8,who=Depends(identity)): return service.records(who,pid,cid,offset,limit)
    @router.get('/checkpoints/{cid}/export')
    def exported(pid:str,cid:str,who=Depends(identity)):
        return Response(canonical(service.export(who,pid,cid)),media_type='application/json',headers={'Content-Disposition':'attachment; filename="magnetron-local-semantic-review.json"','X-Magnetron-Evidence':'local_review_not_qualified'})
    @router.get('/checkpoints/{cid}/records/{rid}/assets/{name}')
    def asset(pid:str,cid:str,rid:str,name:str,who=Depends(identity)):
        raw,mime=service.asset(who,pid,cid,rid,name)
        return Response(raw,media_type=mime,headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Disposition':'inline'})
    @router.post('/studies',status_code=201)
    def diagnose(pid:str,body:SemanticDiagnosis,who=Depends(identity)): return service.diagnose(who,pid,body)
    @router.get('/studies/{sid}')
    def study(pid:str,sid:str,who=Depends(identity)): return service.get(who,pid,sid)
    @router.post('/studies/{sid}/decisions')
    def decision(pid:str,sid:str,body:SemanticDecision,who=Depends(identity)): return service.decision(who,pid,sid,body)
    @router.post('/studies/{sid}/proposals',status_code=201)
    def proposal(pid:str,sid:str,body:TargetProposal,who=Depends(identity)): return service.proposal(who,pid,sid,body)
    @router.post('/studies/{sid}/checks')
    def audit(pid:str,sid:str,body:SemanticAction,who=Depends(identity)): return service.audit(who,pid,sid,body)
    @router.post('/studies/{sid}/jobs/step')
    def step(pid:str,sid:str,body:SemanticAction,who=Depends(identity)): return service.step(who,pid,sid,body)
    @router.post('/studies/{sid}/jobs/recover')
    def recover(pid:str,sid:str,body:SemanticAction,who=Depends(identity)): return service.recover(who,pid,sid,body)
    @router.post('/studies/{sid}/cancel')
    def cancel(pid:str,sid:str,body:SemanticAction,who=Depends(identity)): return service.cancel(who,pid,sid,body)
    @router.post('/studies/{sid}/approval')
    def approve(pid:str,sid:str,body:SemanticApproval,who=Depends(identity)): return service.approve(who,pid,sid,body)
    @router.post('/studies/{sid}/fixture-release',status_code=202)
    def release(pid:str,sid:str,body:SemanticRelease,idempotency_key:str=Header(min_length=8,max_length=100),who=Depends(identity)): return service.release(who,pid,sid,body,idempotency_key)
    return router
