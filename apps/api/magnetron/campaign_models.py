from sqlalchemy import ForeignKey,String,Integer,JSON
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base,uid,now


class Campaign(Base):
    __tablename__='dataset_campaigns'
    id: Mapped[str]=mapped_column(String(64),primary_key=True,default=uid)
    project_id: Mapped[str]=mapped_column(ForeignKey('projects.id'),index=True)
    owner_id: Mapped[str]=mapped_column(ForeignKey('principals.id'))
    revision: Mapped[int]=mapped_column(Integer,default=1)
    state: Mapped[str]=mapped_column(String(40),default='researching')
    binding_digest: Mapped[str]=mapped_column(String(64))
    spec_key: Mapped[str]=mapped_column(String(300))
    spec_digest: Mapped[str]=mapped_column(String(64))
    data: Mapped[dict]=mapped_column(JSON,default=dict)
    result_id: Mapped[str | None]=mapped_column(ForeignKey('checkpoints.id'),nullable=True)
    created_at: Mapped[str]=mapped_column(String(50),default=now)
    __mapper_args__={'version_id_col':revision,'version_id_generator':False}
