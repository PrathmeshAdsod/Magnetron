from fastapi import APIRouter,Depends
from .verifier_contracts import VerifierRegister,VerifierReview,VerifierProbe


def verifier_routes(service,identity):
    router=APIRouter(prefix='/api/projects/{pid}/verifiers',tags=['Reviewed custom criteria'])
    @router.get('')
    def overview(pid:str,actor=Depends(identity)):return service.overview(actor,pid)
    @router.post('',status_code=201)
    def register(pid:str,body:VerifierRegister,actor=Depends(identity)):return service.register(actor,pid,body)
    @router.get('/{vid}')
    def get(pid:str,vid:str,actor=Depends(identity)):return service.get(actor,pid,vid)
    @router.post('/{vid}/review')
    def review(pid:str,vid:str,body:VerifierReview,actor=Depends(identity)):return service.review(actor,pid,vid,body)
    @router.post('/{vid}/probe')
    def probe(pid:str,vid:str,body:VerifierProbe,actor=Depends(identity)):return service.probe(actor,pid,vid,body)
    return router
