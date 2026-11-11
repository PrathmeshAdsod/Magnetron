"""Durable control-plane records. No provider receipt implies quality/release."""
from sqlalchemy import JSON, BigInteger, CheckConstraint, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base, now, uid


class Invitation(Base):
    __tablename__ = "project_invitations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    email: Mapped[str] = mapped_column(String(254))
    role: Mapped[str] = mapped_column(String(20))
    invited_by: Mapped[str] = mapped_column(ForeignKey("principals.id"))
    expires_at: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    accepted_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (CheckConstraint("role IN ('editor','viewer')", name="invitation_role"),)


class Delivery(Base):
    __tablename__ = "task_deliveries"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    event_id: Mapped[str] = mapped_column(ForeignKey("outbox.id"), unique=True)
    operation_id: Mapped[str] = mapped_column(ForeignKey("work_items.id"))
    envelope_digest: Mapped[str] = mapped_column(String(64))
    state: Mapped[str] = mapped_column(String(20), default="pending")
    generation: Mapped[int] = mapped_column(Integer, default=1)
    lease_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lease_until: Mapped[int | None] = mapped_column(Integer, nullable=True)
    remote_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    __table_args__ = (Index("ix_delivery_recovery", "project_id", "state", "lease_until"),)


class MoneyGrant(Base):
    __tablename__ = "money_grants"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    authorized_by: Mapped[str] = mapped_column(ForeignKey("principals.id"))
    binding_digest: Mapped[str] = mapped_column(String(64))
    currency: Mapped[str] = mapped_column(String(3))
    ceiling_micros: Mapped[int] = mapped_column(BigInteger)
    reserved_micros: Mapped[int] = mapped_column(BigInteger, default=0)
    spent_micros: Mapped[int] = mapped_column(BigInteger, default=0)
    status: Mapped[str] = mapped_column(String(20), default="active")
    expires_at: Mapped[int] = mapped_column(Integer)
    attempt_ceiling: Mapped[int] = mapped_column(Integer, default=1)
    attempts_admitted: Mapped[int] = mapped_column(Integer, default=0)
    __table_args__ = (CheckConstraint("ceiling_micros >= 0 AND reserved_micros >= 0 AND spent_micros >= 0 AND reserved_micros + spent_micros <= ceiling_micros", name="money_exposure"),CheckConstraint("attempt_ceiling >= 1 AND attempts_admitted >= 0 AND attempts_admitted <= attempt_ceiling",name="money_attempt_ceiling"))


class MoneyAttempt(Base):
    __tablename__ = "money_attempts"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    grant_id: Mapped[str] = mapped_column(ForeignKey("money_grants.id"))
    request_digest: Mapped[str] = mapped_column(String(64))
    reserved_micros: Mapped[int] = mapped_column(BigInteger)
    actual_micros: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="reserved")
    receipt_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    __table_args__ = (CheckConstraint("reserved_micros > 0 AND (actual_micros IS NULL OR (actual_micros >= 0 AND actual_micros <= reserved_micros))", name="money_attempt_amount"),)


class ResearchRecord(Base):
    __tablename__ = "research_records"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    sequence: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(40))
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    parent_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("project_id", "sequence"), Index("ix_research_kind", "project_id", "kind", "sequence"))
