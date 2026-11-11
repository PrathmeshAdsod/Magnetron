from sqlalchemy import ForeignKey,String,Integer,JSON,Boolean,UniqueConstraint,Index,text
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base,uid,now


class CustomVerifier(Base):
    __tablename__='custom_verifiers'
    id: Mapped[str]=mapped_column(String(64),primary_key=True,default=uid)
    project_id: Mapped[str]=mapped_column(ForeignKey('projects.id'),index=True)
    key: Mapped[str]=mapped_column(String(40))
    version: Mapped[int]=mapped_column(Integer)
    revision: Mapped[int]=mapped_column(Integer,default=1)
    status: Mapped[str]=mapped_column(String(40),default='draft')
    active: Mapped[bool]=mapped_column(Boolean,default=False)
    artifact_key: Mapped[str]=mapped_column(String(300))
    definition_digest: Mapped[str]=mapped_column(String(64))
    artifact_digest: Mapped[str]=mapped_column(String(64))
    engine_digest: Mapped[str]=mapped_column(String(64))
    review: Mapped[dict]=mapped_column(JSON,default=dict)
    created_at: Mapped[str]=mapped_column(String(50),default=now)
    __table_args__=(UniqueConstraint('project_id','key','version'),Index('uq_custom_verifiers_active','project_id','key',unique=True,postgresql_where=text('active'),sqlite_where=text('active=1')))
    __mapper_args__={'version_id_col':revision,'version_id_generator':False}
