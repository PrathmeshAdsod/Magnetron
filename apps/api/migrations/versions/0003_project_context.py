"""Immutable evidence snapshots and separately bounded research operations."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

def scoped():
    return [sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False)]

def col(name, kind, nullable=False):
    return sa.Column(name, kind, nullable=nullable)

def upgrade():
    op.create_table("context_plans", *scoped(), col("sequence", sa.Integer()), col("spec_digest", sa.String(64), True), col("digest", sa.String(64)), col("payload", sa.JSON()), col("created_at", sa.String(50)), sa.UniqueConstraint("project_id", "sequence"))
    op.create_table("context_sources", *scoped(), sa.Column("plan_id", sa.String(64), sa.ForeignKey("context_plans.id"), nullable=False), col("title", sa.String(200)), col("kind", sa.String(40)), col("status", sa.String(30)), col("artifact_key", sa.String(300)), col("digest", sa.String(64)), col("attributes", sa.JSON()), col("created_at", sa.String(50)))
    op.create_table("context_snapshots", *scoped(), sa.Column("plan_id", sa.String(64), sa.ForeignKey("context_plans.id"), nullable=False), col("sequence", sa.Integer()), col("digest", sa.String(64)), col("artifact_key", sa.String(300)), col("created_at", sa.String(50)), sa.UniqueConstraint("project_id", "sequence"))
    op.create_table("context_bindings", *scoped(), sa.Column("workflow_id", sa.String(64), sa.ForeignKey("creation_workflows.id"), nullable=False, unique=True), sa.Column("snapshot_id", sa.String(64), sa.ForeignKey("context_snapshots.id"), nullable=False), col("digest", sa.String(64)))
    op.create_table("context_search_grants", *scoped(), sa.Column("plan_id", sa.String(64), sa.ForeignKey("context_plans.id"), nullable=False), sa.Column("authorized_by", sa.String(64), sa.ForeignKey("principals.id"), nullable=False), col("ceiling", sa.Integer()), col("reserved", sa.Integer()), col("spent", sa.Integer()), col("allow_row_gaps", sa.Boolean()), col("revoked", sa.Boolean()), sa.CheckConstraint("ceiling >= 1 AND reserved >= 0 AND spent >= 0 AND reserved + spent <= ceiling", name="context_search_exposure"))
    op.create_table("context_search_jobs", *scoped(), sa.Column("grant_id", sa.String(64), sa.ForeignKey("context_search_grants.id"), nullable=False), col("query_digest", sa.String(64)), col("payload", sa.JSON()), col("status", sa.String(30)), col("source_id", sa.String(64), True), col("lease_expires", sa.Integer(), True), col("created_at", sa.String(50)), sa.UniqueConstraint("grant_id", "query_digest"))
    for table in ("context_plans", "context_sources", "context_snapshots", "context_bindings", "context_search_grants", "context_search_jobs"):
        op.create_index(f"ix_{table}_project_id", table, ["project_id"])
        if op.get_bind().dialect.name == "postgresql":
            op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
            op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
            op.execute(f"""CREATE POLICY {table}_scope ON {table}
                USING (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))
                WITH CHECK (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))""")

def downgrade():
    raise RuntimeError("Destructive downgrade requires a reviewed recovery plan")
