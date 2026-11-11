"""Durable local jobs with project and checkpoint isolation. No production grants."""
from alembic import op
import sqlalchemy as sa
revision='0007'
down_revision='0006'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('local_evaluations',sa.Column('id',sa.String(64),primary_key=True),
        sa.Column('project_id',sa.String(64),sa.ForeignKey('projects.id'),nullable=False),
        sa.Column('checkpoint_id',sa.String(64),sa.ForeignKey('checkpoints.id'),nullable=False),
        sa.Column('row_id',sa.String(100),nullable=False),sa.Column('record_digest',sa.String(64),nullable=False),
        sa.Column('binding_digest',sa.String(64),nullable=False),sa.Column('requester',sa.String(64),sa.ForeignKey('principals.id'),nullable=False),
        sa.Column('revision',sa.Integer(),nullable=False),sa.Column('state',sa.String(30),nullable=False),sa.Column('job',sa.JSON(),nullable=False),
        sa.Column('result_key',sa.String(300),nullable=True),sa.Column('result_digest',sa.String(64),nullable=True),sa.Column('created_at',sa.String(50),nullable=False),
        sa.UniqueConstraint('project_id','binding_digest',name='uq_local_evaluation_binding'))
    op.create_index('ix_local_evaluations_project_id','local_evaluations',['project_id'])
    if op.get_bind().dialect.name=='postgresql':
        op.execute('ALTER TABLE local_evaluations ENABLE ROW LEVEL SECURITY')
        op.execute('ALTER TABLE local_evaluations FORCE ROW LEVEL SECURITY')
        scope="EXISTS (SELECT 1 FROM projects p WHERE p.id=local_evaluations.project_id) AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id=local_evaluations.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role IN ('owner','editor','reviewer'))"
        owner=scope+" AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id=local_evaluations.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role='owner')"
        check=owner+" AND EXISTS (SELECT 1 FROM checkpoints c WHERE c.id=local_evaluations.checkpoint_id AND c.project_id=local_evaluations.project_id)"
        op.execute(f'CREATE POLICY local_evaluations_read ON local_evaluations FOR SELECT USING ({scope})')
        op.execute(f'CREATE POLICY local_evaluations_insert ON local_evaluations FOR INSERT WITH CHECK ({check})')
        op.execute(f'CREATE POLICY local_evaluations_update ON local_evaluations FOR UPDATE USING ({owner}) WITH CHECK ({check})')


def downgrade(): raise RuntimeError('Destructive downgrade requires a reviewed recovery plan')
