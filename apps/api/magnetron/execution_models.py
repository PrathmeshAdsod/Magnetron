from sqlalchemy import JSON, CheckConstraint, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base, now, uid

class SpecVersion(Base):
    __tablename__ = "spec_versions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    sequence: Mapped[int] = mapped_column(Integer)
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("project_id", "sequence"),)

class Workflow(Base):
    __tablename__ = "creation_workflows"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    spec_id: Mapped[str] = mapped_column(ForeignKey("spec_versions.id"))
    spec_digest: Mapped[str] = mapped_column(String(64))
    policy_digest: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(40), default="research_queued")
    revision: Mapped[int] = mapped_column(Integer, default=1)
    head_at_start: Mapped[str | None] = mapped_column(String(64), nullable=True)
    preview_key: Mapped[str | None] = mapped_column(String(300), nullable=True)
    preview_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    result_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __mapper_args__ = {"version_id_col": revision, "version_id_generator": False}
    __table_args__ = (Index("ix_creation_workflows_project_created", "project_id", "created_at"),)

class Budget(Base):
    __tablename__ = "execution_budgets"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    workflow_id: Mapped[str] = mapped_column(ForeignKey("creation_workflows.id"))
    phase: Mapped[str] = mapped_column(String(20))
    ceiling: Mapped[int] = mapped_column(Integer)
    reserved: Mapped[int] = mapped_column(Integer, default=0)
    spent: Mapped[int] = mapped_column(Integer, default=0)
    unit: Mapped[str] = mapped_column(String(20), default="fixture_unit")
    binding_digest: Mapped[str] = mapped_column(String(64))
    authorized_by: Mapped[str] = mapped_column(ForeignKey("principals.id"))
    __table_args__ = (UniqueConstraint("workflow_id", "phase"), CheckConstraint("ceiling >= 0 AND reserved >= 0 AND spent >= 0 AND reserved + spent <= ceiling", name="valid_budget_exposure"))

class WorkItem(Base):
    __tablename__ = "work_items"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=uid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    workflow_id: Mapped[str] = mapped_column(ForeignKey("creation_workflows.id"))
    budget_id: Mapped[str] = mapped_column(ForeignKey("execution_budgets.id"))
    phase: Mapped[str] = mapped_column(String(20))
    offset: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    reserved: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(30), default="queued", index=True)
    lease_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lease_expires: Mapped[int | None] = mapped_column(Integer, nullable=True)
    artifact_key: Mapped[str | None] = mapped_column(String(300), nullable=True)
    artifact_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    receipt: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    issue: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[str] = mapped_column(String(50), default=now)
    __table_args__ = (UniqueConstraint("workflow_id", "phase", "offset"), CheckConstraint('quantity > 0 AND reserved > 0 AND "offset" >= 0', name="valid_work_item"), Index("ix_work_items_recovery", "project_id", "status", "lease_expires"))
