from fastapi import APIRouter, Depends, Header
from .identity import AcceptInvite, BootstrapInput, InviteInput
from .scope import DomainError


def identity_routes(service, identity, verifier):
    router = APIRouter(tags=["Identity and project membership"])

    def external(authorization: str | None = Header(default=None)):
        if verifier is None: raise DomainError(503, "Verified identity adapter is not active")
        if not authorization or not authorization.startswith("Bearer "): raise DomainError(401, "Bearer identity is required")
        try: return verifier.verify(authorization[7:])
        except Exception: raise DomainError(401, "Identity token is invalid, expired or revoked") from None

    @router.post("/api/identity/workspace", status_code=201)
    def bootstrap(body: BootstrapInput, who=Depends(external)):
        return service.bootstrap(who, body.workspace_name)

    @router.post("/api/identity/accept-invitation")
    def accept(body: AcceptInvite, who=Depends(external)):
        return service.accept(who, body.token)

    @router.post("/api/projects/{pid}/invitations", status_code=201)
    def invite(pid: str, body: InviteInput, who=Depends(identity)):
        return service.invite(who, pid, body)

    @router.post("/api/projects/{pid}/invitations/{iid}/revoke")
    def revoke(pid: str, iid: str, who=Depends(identity)):
        return service.revoke(who, pid, iid)

    return router
