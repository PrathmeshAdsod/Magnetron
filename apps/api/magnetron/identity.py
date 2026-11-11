"""Identity commands use an explicit management store; never email-domain joining."""
import hashlib
import re
import secrets
import time
from typing import Literal
from pydantic import Field, field_validator
from sqlalchemy import select, update
from .contracts import Contract
from .db import Account, Membership, Principal, Project, uid
from .platform_models import Invitation
from .scope import DomainError, project_scope


class InviteInput(Contract):
    email: str = Field(min_length=3, max_length=254)
    role: Literal["editor", "viewer"]
    lifetime_hours: int = Field(default=24, ge=1, le=168, strict=True)

    @field_validator("email")
    @classmethod
    def email_address(cls, value):
        if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}", value):
            raise ValueError("Use an explicit email address; domains do not grant membership")
        return value.casefold()


class BootstrapInput(Contract):
    workspace_name: str = Field(min_length=2, max_length=100)


class AcceptInvite(Contract):
    token: str = Field(pattern=r"^[A-Za-z0-9_-]{40,100}$")


class IdentityService:
    def __init__(self, sessions, *, management_sessions=None):
        self.sessions = sessions
        self.management = management_sessions

    def resolve(self, external):
        with self.sessions() as session:
            principal = session.scalar(select(Principal).where(Principal.issuer == external.issuer, Principal.subject == external.subject))
            if principal is None:
                raise DomainError(401, "Verified identity needs an explicit workspace or invitation")
            return principal.id

    def _management(self):
        if self.management is None:
            raise DomainError(503, "Reviewed identity management composition is not configured")
        return self.management.begin()

    def bootstrap(self, external, name):
        if not external.verified_email:
            raise DomainError(401, "Verified email is required")
        with self._management() as session:
            existing = session.scalar(select(Principal).where(Principal.issuer == external.issuer, Principal.subject == external.subject))
            if existing:
                return {"principal_id": existing.id, "account_id": existing.account_id, "created": False}
            account = Account(id=uid(), name=name)
            session.add(account); session.flush()
            principal = Principal(id=uid(), account_id=account.id, issuer=external.issuer, subject=external.subject)
            session.add(principal); session.flush()
            return {"principal_id": principal.id, "account_id": account.id, "created": True}

    def invite(self, actor, pid, body):
        token = secrets.token_urlsafe(32)
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            invite = Invitation(project_id=pid, token_hash=hashlib.sha256(token.encode()).hexdigest(), email=body.email,
                role=body.role, invited_by=actor, expires_at=int(time.time()) + body.lifetime_hours * 3600)
            session.add(invite); session.flush()
            return {"id": invite.id, "token": token, "expires_at": invite.expires_at, "delivery": "not_sent", "role": invite.role}

    def revoke(self, actor, pid, invitation_id):
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            changed = session.execute(update(Invitation).where(Invitation.id == invitation_id, Invitation.project_id == pid, Invitation.status == "pending").values(status="revoked")).rowcount
            if changed != 1: raise DomainError(409, "Invitation is unavailable or already consumed")
            return {"status": "revoked"}

    def accept(self, external, token):
        if not external.verified_email:
            raise DomainError(401, "Verified email is required")
        with self._management() as session:
            invite = session.scalar(select(Invitation).where(Invitation.token_hash == hashlib.sha256(token.encode()).hexdigest()).with_for_update())
            if invite is None or invite.email != external.verified_email.casefold() or invite.expires_at <= int(time.time()):
                raise DomainError(404, "Invitation is unavailable for this verified identity")
            project = session.get(Project, invite.project_id)
            inviter = session.get(Membership, (invite.project_id, invite.invited_by))
            if project is None or inviter is None or inviter.role != "owner":
                raise DomainError(409, "Inviter no longer has authority; request a fresh invitation")
            principal = session.scalar(select(Principal).where(Principal.issuer == external.issuer, Principal.subject == external.subject))
            if invite.status == "accepted" and principal and invite.accepted_by == principal.id:
                return {"project_id": project.id, "principal_id": principal.id, "accepted": True}
            if invite.status != "pending": raise DomainError(409, "Invitation has already ended")
            if principal and principal.account_id != project.account_id:
                raise DomainError(409, "Cross-account identity joining requires the separate multi-account design")
            if principal is None:
                principal = Principal(id=uid(), account_id=project.account_id, issuer=external.issuer, subject=external.subject)
                session.add(principal); session.flush()
            if session.get(Membership, (project.id, principal.id)) is not None:
                raise DomainError(409, "Existing membership cannot be replaced by an invitation")
            changed = session.execute(update(Invitation).where(Invitation.id == invite.id, Invitation.status == "pending").values(status="accepted", accepted_by=principal.id)).rowcount
            if changed != 1: raise DomainError(409, "Invitation changed concurrently")
            session.add(Membership(project_id=project.id, principal_id=principal.id, role=invite.role))
            return {"project_id": project.id, "principal_id": principal.id, "accepted": True}
