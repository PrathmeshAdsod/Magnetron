"""Private ingestion and reviewed criteria; no production role grants."""
from alembic import op
import sqlalchemy as sa
revision='0009'
down_revision='0008'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('document_ingestions',sa.Column('id',sa.String(64),primary_key=True),
        sa.Column('project_id',sa.String(64),sa.ForeignKey('projects.id'),nullable=False),sa.Column('plan_id',sa.String(64),sa.ForeignKey('context_plans.id'),nullable=False),
        sa.Column('requester',sa.String(64),sa.ForeignKey('principals.id'),nullable=False),sa.Column('revision',sa.Integer(),nullable=False),sa.Column('state',sa.String(40),nullable=False),
        sa.Column('binding_digest',sa.String(64),nullable=False),sa.Column('request_digest',sa.String(64),nullable=False),sa.Column('data',sa.JSON(),nullable=False),
        sa.Column('source_id',sa.String(64),sa.ForeignKey('context_sources.id'),nullable=True),sa.Column('created_at',sa.String(50),nullable=False),sa.UniqueConstraint('project_id','request_digest'))
    op.create_index('ix_document_ingestions_project_id','document_ingestions',['project_id'])
    op.create_table('custom_verifiers',sa.Column('id',sa.String(64),primary_key=True),sa.Column('project_id',sa.String(64),sa.ForeignKey('projects.id'),nullable=False),
        sa.Column('key',sa.String(40),nullable=False),sa.Column('version',sa.Integer(),nullable=False),sa.Column('revision',sa.Integer(),nullable=False),
        sa.Column('status',sa.String(40),nullable=False),sa.Column('active',sa.Boolean(),nullable=False),sa.Column('artifact_key',sa.String(300),nullable=False),
        sa.Column('definition_digest',sa.String(64),nullable=False),sa.Column('artifact_digest',sa.String(64),nullable=False),sa.Column('engine_digest',sa.String(64),nullable=False),
        sa.Column('review',sa.JSON(),nullable=False),sa.Column('created_at',sa.String(50),nullable=False),sa.UniqueConstraint('project_id','key','version'))
    op.create_index('ix_custom_verifiers_project_id','custom_verifiers',['project_id'])
    op.create_index('uq_custom_verifiers_active','custom_verifiers',['project_id','key'],unique=True,postgresql_where=sa.text('active'),sqlite_where=sa.text('active=1'))
    if op.get_bind().dialect.name=='postgresql':
        for table in ('document_ingestions','custom_verifiers'):
            op.execute(f'ALTER TABLE {table} ENABLE ROW LEVEL SECURITY');op.execute(f'ALTER TABLE {table} FORCE ROW LEVEL SECURITY')
            owner=f"EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id) AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id={table}.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role='owner')"
            readable=owner if table=='document_ingestions' else f'EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id)'
            check=owner
            if table=='custom_verifiers':check+=" AND artifact_key LIKE project_id || '/%'"
            if table=='document_ingestions':check+=" AND EXISTS (SELECT 1 FROM context_plans c WHERE c.id=document_ingestions.plan_id AND c.project_id=document_ingestions.project_id) AND (source_id IS NULL OR EXISTS (SELECT 1 FROM context_sources c WHERE c.id=document_ingestions.source_id AND c.project_id=document_ingestions.project_id))"
            op.execute(f'CREATE POLICY {table}_scope ON {table} USING ({readable}) WITH CHECK ({check})')


def downgrade():raise RuntimeError('Destructive downgrade needs a reviewed recovery plan')
