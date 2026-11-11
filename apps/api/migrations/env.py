import os
from alembic import context
from sqlalchemy import create_engine
from magnetron.db import Base
from magnetron import execution_models  # register the current schema for comparison
from magnetron import context_models
from magnetron import platform_models
from magnetron import workbench_models
from magnetron import local_eval_models
from magnetron import campaign_models
from magnetron import document_models,verifier_models

url = os.environ["MAGNETRON_DATABASE_URL"]
if context.is_offline_mode():
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
else:
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction(): context.run_migrations()
