from fastapi import APIRouter,Depends
from fastapi.responses import Response
from .document_contracts import DocumentUpload,DocumentAction,DocumentTranscript


def document_routes(service,identity):
    router=APIRouter(prefix='/api/projects/{pid}/context/ingestions',tags=['Private document ingestion'])
    @router.get('')
    def overview(pid:str,actor=Depends(identity)):return service.overview(actor,pid)
    @router.post('',status_code=201)
    def queue(pid:str,body:DocumentUpload,actor=Depends(identity)):return service.queue(actor,pid,body)
    @router.get('/{jid}')
    def get(pid:str,jid:str,actor=Depends(identity)):return service.get(actor,pid,jid)
    @router.get('/{jid}/original')
    def original(pid:str,jid:str,actor=Depends(identity)):
        job=service.get(actor,pid,jid);extension={'text':'txt','markdown':'md'}.get(job['format'],job['format'])
        return Response(service.original(actor,pid,jid),media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="review-original.{extension}"'})
    @router.post('/{jid}/cancel')
    def cancel(pid:str,jid:str,body:DocumentAction,actor=Depends(identity)):return service.control(actor,pid,jid,body,'cancel')
    @router.post('/{jid}/recover')
    def recover(pid:str,jid:str,body:DocumentAction,actor=Depends(identity)):return service.control(actor,pid,jid,body,'recover')
    @router.post('/{jid}/transcript')
    def transcript(pid:str,jid:str,body:DocumentTranscript,actor=Depends(identity)):return service.transcript(actor,pid,jid,body)
    return router
