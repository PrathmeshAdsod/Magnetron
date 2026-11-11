from fastapi import APIRouter, Depends
from fastapi.responses import Response
from .research import CalibrationInput, ConstructControls, ExperimentInput, FeedbackInput, ObservationInput, WithdrawInput


def research_routes(service,identity):
    router=APIRouter(prefix="/api/projects/{pid}/research",tags=["Internal research; unqualified procedural controls"])
    @router.get("")
    def overview(pid:str,who=Depends(identity)): return service.overview(who,pid)
    @router.post("/controls",status_code=201)
    def controls(pid:str,body:ConstructControls,who=Depends(identity)): return service.controls(who,pid,body)
    @router.post("/experiments",status_code=201)
    def experiment(pid:str,body:ExperimentInput,who=Depends(identity)): return service.experiment(who,pid,body)
    @router.post("/observations",status_code=201)
    def observation(pid:str,body:ObservationInput,who=Depends(identity)): return service.observation(who,pid,body)
    @router.post("/feedback",status_code=201)
    def feedback(pid:str,body:FeedbackInput,who=Depends(identity)): return service.feedback(who,pid,body)
    @router.post("/calibration",status_code=201)
    def calibration(pid:str,body:CalibrationInput,who=Depends(identity)): return service.calibrate(who,pid,body)
    @router.post('/withdrawals',status_code=201)
    def withdraw(pid:str,body:WithdrawInput,who=Depends(identity)): return service.withdraw(who,pid,body)
    @router.get("/{rid}/assets/{case_id}/{part_id}")
    def asset(pid:str,rid:str,case_id:str,part_id:str,who=Depends(identity)):
        raw,mime=service.asset(who,pid,rid,case_id,part_id)
        return Response(raw,media_type=mime,headers={"Content-Disposition":"inline" if mime.startswith(("image/","audio/","video/")) else "attachment; filename=control.json","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"})
    return router
