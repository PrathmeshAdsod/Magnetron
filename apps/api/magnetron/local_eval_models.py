from sqlalchemy import ForeignKey, Integer, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base, now, uid


class LocalEvaluation(Base):
    __tablename__='local_evaluations'
    id: Mapped[str]=mapped_column(String(64),primary_key=True,default=uid)
    project_id: Mapped[str]=mapped_column(ForeignKey('projects.id'),index=True)
    checkpoint_id: Mapped[str]=mapped_column(ForeignKey('checkpoints.id'))
    row_id: Mapped[str]=mapped_column(String(100))
    record_digest: Mapped[str]=mapped_column(String(64))
    binding_digest: Mapped[str]=mapped_column(String(64))
    requester: Mapped[str]=mapped_column(ForeignKey('principals.id'))
    revision: Mapped[int]=mapped_column(Integer,default=1)
    state: Mapped[str]=mapped_column(String(30),default='queued')
    job: Mapped[dict]=mapped_column(JSON,default=dict)
    result_key: Mapped[str | None]=mapped_column(String(300),nullable=True)
    result_digest: Mapped[str | None]=mapped_column(String(64),nullable=True)
    created_at: Mapped[str]=mapped_column(String(50),default=now)
    __mapper_args__={'version_id_col':revision,'version_id_generator':False}
    __table_args__=(UniqueConstraint('project_id','binding_digest',name='uq_local_evaluation_binding'),)
