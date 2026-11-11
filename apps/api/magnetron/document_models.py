from sqlalchemy import ForeignKey,String,Integer,JSON,UniqueConstraint
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base,uid,now


class DocumentJob(Base):
    __tablename__='document_ingestions'
    id: Mapped[str]=mapped_column(String(64),primary_key=True,default=uid)
    project_id: Mapped[str]=mapped_column(ForeignKey('projects.id'),index=True)
    plan_id: Mapped[str]=mapped_column(ForeignKey('context_plans.id'))
    requester: Mapped[str]=mapped_column(ForeignKey('principals.id'))
    revision: Mapped[int]=mapped_column(Integer,default=1)
    state: Mapped[str]=mapped_column(String(40),default='queued')
    binding_digest: Mapped[str]=mapped_column(String(64))
    request_digest: Mapped[str]=mapped_column(String(64))
    data: Mapped[dict]=mapped_column(JSON)
    source_id: Mapped[str | None]=mapped_column(ForeignKey('context_sources.id'),nullable=True)
    created_at: Mapped[str]=mapped_column(String(50),default=now)
    __table_args__=(UniqueConstraint('project_id','request_digest'),)
    __mapper_args__={'version_id_col':revision,'version_id_generator':False}
