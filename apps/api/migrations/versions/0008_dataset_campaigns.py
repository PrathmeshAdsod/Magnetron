"""Project-private local workflow authority; no live activation or production grants."""
from alembic import op
import sqlalchemy as sa
revision='0008'
down_revision='0007'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('dataset_campaigns',sa.Column('id',sa.String(64),primary_key=True),
        sa.Column('project_id',sa.String(64),sa.ForeignKey('projects.id'),nullable=False),
        sa.Column('owner_id',sa.String(64),sa.ForeignKey('principals.id'),nullable=False),
        sa.Column('revision',sa.Integer(),nullable=False),sa.Column('state',sa.String(40),nullable=False),
        sa.Column('binding_digest',sa.String(64),nullable=False),sa.Column('spec_key',sa.String(300),nullable=False),sa.Column('spec_digest',sa.String(64),nullable=False),
        sa.Column('data',sa.JSON(),nullable=False),sa.Column('result_id',sa.String(64),sa.ForeignKey('checkpoints.id'),nullable=True),sa.Column('created_at',sa.String(50),nullable=False))
    op.create_index('ix_dataset_campaigns_project_id','dataset_campaigns',['project_id'])
    if op.get_bind().dialect.name=='postgresql':
        op.execute('ALTER TABLE dataset_campaigns ENABLE ROW LEVEL SECURITY')
        op.execute('ALTER TABLE dataset_campaigns FORCE ROW LEVEL SECURITY')
        scope="EXISTS (SELECT 1 FROM projects p WHERE p.id=dataset_campaigns.project_id) AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id=dataset_campaigns.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role='owner')"
        check=scope+" AND (result_id IS NULL OR EXISTS (SELECT 1 FROM checkpoints c WHERE c.id=dataset_campaigns.result_id AND c.project_id=dataset_campaigns.project_id))"
        op.execute(f'CREATE POLICY dataset_campaigns_scope ON dataset_campaigns USING ({scope}) WITH CHECK ({check})')


def downgrade():raise RuntimeError('Destructive downgrade needs a reviewed recovery plan')
