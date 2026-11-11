from fastapi import APIRouter,Depends,Header
from fastapi.responses import Response
from .campaign_contracts import CampaignStart,CampaignAction,CampaignAcceptance,CampaignBuild,CampaignFeedback,CampaignRelease


def campaign_routes(service,identity):
    router=APIRouter(prefix='/api/projects/{pid}/dataset-workflows',tags=['Seven-family local workflows; no real production'])
    @router.get('')
    def overview(pid:str,who=Depends(identity)):return service.overview(who,pid)
    @router.post('',status_code=201)
    def start(pid:str,body:CampaignStart,idempotency_key:str=Header(min_length=8,max_length=100),who=Depends(identity)):return service.start(who,pid,body,idempotency_key)
    @router.get('/{cid}')
    def get(pid:str,cid:str,who=Depends(identity)):return service.get(who,pid,cid)
    @router.post('/{cid}/step')
    def step(pid:str,cid:str,body:CampaignAction,who=Depends(identity)):return service.step(who,pid,cid,body)
    @router.post('/{cid}/direction')
    def accept(pid:str,cid:str,body:CampaignAcceptance,who=Depends(identity)):return service.accept(who,pid,cid,body)
    @router.post('/{cid}/local-build',status_code=202)
    def build(pid:str,cid:str,body:CampaignBuild,idempotency_key:str=Header(min_length=8,max_length=100),who=Depends(identity)):return service.build(who,pid,cid,body,idempotency_key)
    @router.post('/{cid}/local-release',status_code=202)
    def release(pid:str,cid:str,body:CampaignRelease,idempotency_key:str=Header(min_length=8,max_length=100),who=Depends(identity)):return service.release(who,pid,cid,body,idempotency_key)
    @router.post('/{cid}/feedback')
    def feedback(pid:str,cid:str,body:CampaignFeedback,who=Depends(identity)):return service.feedback(who,pid,cid,body)
    @router.post('/{cid}/cancel')
    def cancel(pid:str,cid:str,body:CampaignAction,who=Depends(identity)):return service.control(who,pid,cid,body,'cancel')
    @router.post('/{cid}/recover')
    def recover(pid:str,cid:str,body:CampaignAction,who=Depends(identity)):return service.control(who,pid,cid,body,'recover')
    @router.get('/{cid}/bundle')
    def bundle(pid:str,cid:str,who=Depends(identity)):
        return Response(service.bundle(who,pid,cid),media_type='application/zip',headers={'Content-Disposition':'attachment; filename="magnetron-local-review.zip"','Cache-Control':'no-store','X-Magnetron-Evidence':'local_review_not_qualified'})
    @router.get('/{cid}/preview/{rid}/assets/{name}')
    def preview_asset(pid:str,cid:str,rid:str,name:str,who=Depends(identity)):
        raw,mime=service.preview_asset(who,pid,cid,rid,name)
        return Response(raw,media_type=mime,headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
    return router
