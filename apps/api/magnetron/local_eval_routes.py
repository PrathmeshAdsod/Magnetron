from fastapi import APIRouter, Depends
from fastapi.responses import Response
from .local_eval_contracts import EvaluationRequest, EvaluationAction, MediaReview
from .execution_contracts import FixtureConsent


def local_eval_routes(service,identity):
    router=APIRouter(prefix='/api/projects/{pid}/local-evaluations',tags=['Local isolated evaluations; unqualified'])
    @router.post('',status_code=202)
    def queue(pid:str,body:EvaluationRequest,who=Depends(identity)): return service.queue(who,pid,body)
    @router.get('')
    def jobs(pid:str,checkpoint_id:str,row_id:str,who=Depends(identity)): return service.list(who,pid,checkpoint_id,row_id)
    @router.post('/examples',status_code=201)
    def examples(pid:str,body:FixtureConsent,who=Depends(identity)):
        from .local_eval_examples import examples
        return examples(service,who,pid)
    @router.get('/{jid}')
    def get(pid:str,jid:str,who=Depends(identity)): return service.get(who,pid,jid)
    @router.post('/{jid}/cancel')
    def cancel(pid:str,jid:str,body:EvaluationAction,who=Depends(identity)): return service.action(who,pid,jid,body,'cancel')
    @router.post('/{jid}/recover')
    def recover(pid:str,jid:str,body:EvaluationAction,who=Depends(identity)): return service.action(who,pid,jid,body,'recover')
    @router.post('/{jid}/observations',status_code=201)
    def review(pid:str,jid:str,body:MediaReview,who=Depends(identity)): return service.review(who,pid,jid,body)
    @router.get('/{jid}/preview')
    def preview(pid:str,jid:str,who=Depends(identity)):
        raw,mime=service.derivative(who,pid,jid)
        return Response(raw,media_type=mime,headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
    @router.get('/{jid}/source')
    def source(pid:str,jid:str,who=Depends(identity)):
        raw,mime=service.source(who,pid,jid)
        return Response(raw,media_type=mime,headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
    return router
