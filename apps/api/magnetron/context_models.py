"""Project-private evidence ledger. Text bodies live in immutable artifacts."""
from sqlalchemy import JSON, ForeignKey, Integer, String, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base, now, uid

class ContextPlan(Base):
    __tablename__ = "context_plans"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    sequence: Mapped[int] = mapped_column(Integer)
    spec_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("project_id", "sequence"),)

class ContextSource(Base):
    __tablename__ = "context_sources"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    plan_id: Mapped[str] = mapped_column(ForeignKey("context_plans.id"))
    title: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(30), default="pending_review")
    artifact_key: Mapped[str] = mapped_column(String(300))
    digest: Mapped[str] = mapped_column(String(64))
    attributes: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(50), default=now)

class ContextSnapshot(Base):
    __tablename__ = "context_snapshots"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    plan_id: Mapped[str] = mapped_column(ForeignKey("context_plans.id"))
    sequence: Mapped[int] = mapped_column(Integer)
    digest: Mapped[str] = mapped_column(String(64))
    artifact_key: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("project_id", "sequence"),)

class ContextBinding(Base):
    __tablename__ = "context_bindings"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    workflow_id: Mapped[str] = mapped_column(ForeignKey("creation_workflows.id"), unique=True)
    snapshot_id: Mapped[str] = mapped_column(ForeignKey("context_snapshots.id"))
    digest: Mapped[str] = mapped_column(String(64))

class SearchGrant(Base):
    __tablename__ = "context_search_grants"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    plan_id: Mapped[str] = mapped_column(ForeignKey("context_plans.id"))
    authorized_by: Mapped[str] = mapped_column(ForeignKey("principals.id"))
    ceiling: Mapped[int] = mapped_column(Integer)
    reserved: Mapped[int] = mapped_column(Integer, default=0)
    spent: Mapped[int] = mapped_column(Integer, default=0)
    allow_row_gaps: Mapped[bool] = mapped_column(default=False)
    revoked: Mapped[bool] = mapped_column(default=False)
    __table_args__ = (CheckConstraint("ceiling >= 1 AND reserved >= 0 AND spent >= 0 AND reserved + spent <= ceiling", name="context_search_exposure"),)

class SearchJob(Base):
    __tablename__ = "context_search_jobs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    grant_id: Mapped[str] = mapped_column(ForeignKey("context_search_grants.id"))
    query_digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(30), default="queued")
    source_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lease_expires: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("grant_id", "query_digest"),)
