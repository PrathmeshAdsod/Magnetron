"""Project-private semantic studies; no production grants or role activation."""
from alembic import op
import sqlalchemy as sa
revision='0006'
down_revision='0005'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('semantic_studies',sa.Column('id',sa.String(64),primary_key=True),
        sa.Column('project_id',sa.String(64),sa.ForeignKey('projects.id'),nullable=False),
        sa.Column('base_id',sa.String(64),sa.ForeignKey('checkpoints.id'),nullable=False),
        sa.Column('revision',sa.Integer(),nullable=False),sa.Column('state',sa.String(30),nullable=False),
        sa.Column('binding_digest',sa.String(64),nullable=False),sa.Column('plan_key',sa.String(300),nullable=False),sa.Column('plan_digest',sa.String(64),nullable=False),
        sa.Column('decisions',sa.JSON(),nullable=False),sa.Column('checks',sa.JSON(),nullable=True),sa.Column('job',sa.JSON(),nullable=True),sa.Column('approval_digest',sa.String(64),nullable=True),
        sa.Column('result_id',sa.String(64),nullable=True),sa.Column('created_at',sa.String(50),nullable=False))
    op.create_index('ix_semantic_studies_project_id','semantic_studies',['project_id'])
    if op.get_bind().dialect.name=='postgresql':
        op.execute('ALTER TABLE semantic_studies ENABLE ROW LEVEL SECURITY')
        op.execute('ALTER TABLE semantic_studies FORCE ROW LEVEL SECURITY')
        scope="EXISTS (SELECT 1 FROM projects p WHERE p.id=semantic_studies.project_id) AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id=semantic_studies.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role IN ('owner','editor','reviewer'))"
        check=scope+" AND EXISTS (SELECT 1 FROM checkpoints c WHERE c.id=semantic_studies.base_id AND c.project_id=semantic_studies.project_id) AND (result_id IS NULL OR EXISTS (SELECT 1 FROM checkpoints c WHERE c.id=semantic_studies.result_id AND c.project_id=semantic_studies.project_id))"
        op.execute(f'CREATE POLICY semantic_studies_scope ON semantic_studies USING ({scope}) WITH CHECK ({check})')


def downgrade(): raise RuntimeError('Destructive downgrade requires a reviewed recovery plan')
