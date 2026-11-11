from sqlalchemy import JSON, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base, now, uid


class SemanticStudy(Base):
    __tablename__='semantic_studies'
    id: Mapped[str]=mapped_column(String(64),primary_key=True,default=uid)
    project_id: Mapped[str]=mapped_column(ForeignKey('projects.id'),index=True)
    base_id: Mapped[str]=mapped_column(ForeignKey('checkpoints.id'))
    revision: Mapped[int]=mapped_column(Integer,default=1)
    state: Mapped[str]=mapped_column(String(30),default='review')
    binding_digest: Mapped[str]=mapped_column(String(64))
    plan_key: Mapped[str]=mapped_column(String(300))
    plan_digest: Mapped[str]=mapped_column(String(64))
    decisions: Mapped[dict]=mapped_column(JSON,default=dict)
    checks: Mapped[dict | None]=mapped_column(JSON,nullable=True)
    job: Mapped[dict | None]=mapped_column(JSON,nullable=True)
    approval_digest: Mapped[str | None]=mapped_column(String(64),nullable=True)
    result_id: Mapped[str | None]=mapped_column(String(64),nullable=True)
    created_at: Mapped[str]=mapped_column(String(50),default=now)
    __mapper_args__={'version_id_col':revision,'version_id_generator':False}
