"""Narrow replaceable boundaries; provider SDKs stay out of domain workflows."""
from dataclasses import dataclass
from typing import Protocol
from .contracts import Row
from .runtime_contracts import LoadedPhase
from sqlalchemy import select
from .db import Principal

@dataclass(frozen=True)
class Invocation:
    operation_id: str
    project_id: str
    workflow_id: str
    phase: str
    offset: int
    quantity: int
    categories: tuple[str, ...]
    context_packs: tuple[dict, ...] = ()
    runtime_pack: LoadedPhase | None = None

@dataclass(frozen=True)
class Receipt:
    operation_id: str
    rows: tuple[dict, ...]
    observed_provider: str
    observed_model: str
    cost: int
    unit: str
    evidence_class: str

class Provider(Protocol):
    is_fixture: bool
    def invoke(self, request: Invocation) -> Receipt: ...

class UnknownOutcome(Exception):
    """May have been accepted remotely; no automatic billable retry."""

class FixtureProvider:
    is_fixture = True
    def invoke(self, request):
        rows = []
        for index in range(request.offset, request.offset + request.quantity):
            rows.append(Row(id=f"F{index + 1:06d}", input=f"Authored fixture case {index + 1}. Policy allows returns within 30 days. This purchase was made {10 + index % 15} days ago.", target="This purchase is within the stated return window. Follow the authorized return procedure.", category=request.categories[index % len(request.categories)], group=f"fixture-{request.workflow_id}-{index}", split="development").model_dump())
        return Receipt(request.operation_id, tuple(rows), "magnetron-fixture", "authored-template-v2", request.quantity, "fixture_unit", "authored_fixture_not_qualified")

@dataclass(frozen=True)
class ExternalIdentity:
    issuer: str
    subject: str
    verified_email: str | None = None

class IdentityVerifier(Protocol):
    def verify(self, token: str) -> ExternalIdentity: ...

def resolve_identity(session, identity):
    # Verifying an external identity is not an organization invitation or role.
    principal = session.scalar(select(Principal).where(Principal.issuer == identity.issuer, Principal.subject == identity.subject))
    if principal is None:
        raise ValueError("Verified identity has no internal membership mapping")
    return principal.id

class FirebaseIdentityVerifier:
    """SDK callable injected by trusted composition; no network in ordinary tests."""
    def __init__(self, project_id, verify_id_token):
        if not project_id or not callable(verify_id_token):
            raise ValueError("Explicit Firebase project and SDK verifier are required")
        self.project_id, self.verify_id_token = project_id, verify_id_token

    def verify(self, token):
        if not token or len(token) > 16000:
            raise ValueError("Invalid identity token")
        claims = self.verify_id_token(token, check_revoked=True)
        issuer = f"https://securetoken.google.com/{self.project_id}"
        subject = claims.get("sub")
        if claims.get("aud") != self.project_id or claims.get("iss") != issuer or not isinstance(subject, str) or not subject or len(subject) > 128 or claims.get("email_verified") is not True:
            raise ValueError("Identity is not verified for this Firebase project")
        email = claims.get("email")
        if email is not None and (not isinstance(email, str) or "@" not in email or len(email) > 254):
            raise ValueError("Invalid verified email claim")
        return ExternalIdentity(issuer, subject, email)
