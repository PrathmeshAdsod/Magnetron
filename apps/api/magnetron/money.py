"""Currency exposure authority, independent of SDKs and instruction text."""
import time
from sqlalchemy import select, update
from .db import Membership
from .platform_models import MoneyAttempt, MoneyGrant
from .scope import DomainError, project_scope


def amount(value, *, positive=False):
    if type(value) is not int or value < (1 if positive else 0) or value > 10**12:
        raise DomainError(422, "Money must use bounded integer micro-units, never floats or fixture units")
    return value


class MoneyLedger:
    def __init__(self, sessions): self.sessions = sessions

    def authorize(self, actor, pid, *, binding_digest, currency, ceiling_micros, expires_at, maximum_attempts=1):
        import re
        amount(ceiling_micros, positive=True)
        if type(maximum_attempts) is not int or not 1<=maximum_attempts<=1000: raise DomainError(422,"Explicit bounded attempt count is required")
        if currency not in {"USD", "EUR", "INR"} or not re.fullmatch(r"[a-f0-9]{64}", binding_digest) or type(expires_at) is not int or not int(time.time()) < expires_at <= int(time.time()) + 86400 * 30:
            raise DomainError(422, "Explicit currency, immutable binding and bounded expiry are required")
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            grant = MoneyGrant(project_id=pid, authorized_by=actor, binding_digest=binding_digest, currency=currency,
                ceiling_micros=ceiling_micros, expires_at=expires_at,attempt_ceiling=maximum_attempts)
            session.add(grant); session.flush()
            return grant.id

    def reserve(self, actor, pid, grant_id, *, operation_id, request_digest, binding_digest, currency, maximum_micros):
        amount(maximum_micros, positive=True)
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            grant = session.scalar(select(MoneyGrant).where(MoneyGrant.id == grant_id, MoneyGrant.project_id == pid))
            if grant is None or grant.status != "active" or grant.expires_at <= int(time.time()) or grant.binding_digest != binding_digest or grant.currency != currency:
                raise DomainError(409, "Monetary grant is missing, expired, revoked or differently bound")
            membership = session.get(Membership, (pid, grant.authorized_by))
            if membership is None or membership.role != "owner": raise DomainError(409, "Grant owner no longer has authority")
            old = session.get(MoneyAttempt, operation_id)
            if old:
                if old.project_id != pid or old.grant_id != grant_id or old.request_digest != request_digest or old.reserved_micros != maximum_micros:
                    raise DomainError(409, "Logical attempt ID is already bound to different content")
                return {"id": old.id, "status": old.status, "new_reservation": False}
            changed = session.execute(update(MoneyGrant).where(MoneyGrant.id == grant_id, MoneyGrant.status == "active",
                MoneyGrant.attempts_admitted < MoneyGrant.attempt_ceiling,
                MoneyGrant.spent_micros + MoneyGrant.reserved_micros + maximum_micros <= MoneyGrant.ceiling_micros).values(reserved_micros=MoneyGrant.reserved_micros + maximum_micros,attempts_admitted=MoneyGrant.attempts_admitted+1)).rowcount
            if changed != 1: raise DomainError(409, "Monetary or attempt ceiling cannot cover this attempt")
            session.add(MoneyAttempt(id=operation_id, project_id=pid, grant_id=grant_id, request_digest=request_digest, reserved_micros=maximum_micros))
            return {"id": operation_id, "status": "reserved", "new_reservation": True}

    def mark_unknown(self, actor, pid, operation_id):
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            attempt = session.scalar(select(MoneyAttempt).where(MoneyAttempt.id == operation_id, MoneyAttempt.project_id == pid))
            if attempt is None or attempt.status not in {"reserved", "unknown"}: raise DomainError(409, "Attempt cannot enter unknown state")
            attempt.status = "unknown"  # No refund or automatic repurchase.

    def settle(self, actor, pid, operation_id, *, actual_micros, receipt_digest):
        import re
        amount(actual_micros)
        if not re.fullmatch(r"[a-f0-9]{64}", receipt_digest): raise DomainError(422, "A captured receipt digest is required")
        with self.sessions.begin() as session:
            project_scope(session, actor, pid, owner=True, lock=True)
            attempt = session.scalar(select(MoneyAttempt).where(MoneyAttempt.id == operation_id, MoneyAttempt.project_id == pid).with_for_update())
            if attempt is None: raise DomainError(404, "Attempt not found")
            if attempt.status == "settled":
                if attempt.actual_micros != actual_micros or attempt.receipt_digest != receipt_digest: raise DomainError(409, "Reconciliation receipt conflicts")
                return {"status": "settled", "duplicate": True}
            if actual_micros > attempt.reserved_micros: raise DomainError(409, "Receipt exceeds reserved ceiling; hold for reconciliation")
            changed = session.execute(update(MoneyGrant).where(MoneyGrant.id == attempt.grant_id, MoneyGrant.reserved_micros >= attempt.reserved_micros)
                .values(reserved_micros=MoneyGrant.reserved_micros - attempt.reserved_micros, spent_micros=MoneyGrant.spent_micros + actual_micros)).rowcount
            if changed != 1: raise DomainError(409, "Reservation cannot be reconciled")
            attempt.actual_micros, attempt.receipt_digest, attempt.status = actual_micros, receipt_digest, "settled"
            return {"status": "settled", "duplicate": False}
