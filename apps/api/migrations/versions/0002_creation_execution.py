"""Versioned creation contracts and bounded execution ledger."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("spec_versions", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("sequence", sa.Integer(), nullable=False), sa.Column("digest", sa.String(64), nullable=False), sa.Column("payload", sa.JSON(), nullable=False), sa.Column("created_at", sa.String(50), nullable=False), sa.UniqueConstraint("project_id", "sequence"))
    op.create_table("creation_workflows", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("spec_id", sa.String(64), sa.ForeignKey("spec_versions.id"), nullable=False), sa.Column("spec_digest", sa.String(64), nullable=False), sa.Column("policy_digest", sa.String(64), nullable=False), sa.Column("status", sa.String(40), nullable=False), sa.Column("revision", sa.Integer(), nullable=False), sa.Column("head_at_start", sa.String(64), nullable=True), sa.Column("preview_key", sa.String(300), nullable=True), sa.Column("preview_digest", sa.String(64), nullable=True), sa.Column("result_id", sa.String(64), nullable=True), sa.Column("created_at", sa.String(50), nullable=False))
    op.create_table("execution_budgets", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("workflow_id", sa.String(64), sa.ForeignKey("creation_workflows.id"), nullable=False), sa.Column("phase", sa.String(20), nullable=False), sa.Column("ceiling", sa.Integer(), nullable=False), sa.Column("reserved", sa.Integer(), nullable=False), sa.Column("spent", sa.Integer(), nullable=False), sa.Column("unit", sa.String(20), nullable=False), sa.Column("binding_digest", sa.String(64), nullable=False), sa.Column("authorized_by", sa.String(64), sa.ForeignKey("principals.id"), nullable=False), sa.UniqueConstraint("workflow_id", "phase"), sa.CheckConstraint("ceiling >= 0 AND reserved >= 0 AND spent >= 0 AND reserved + spent <= ceiling", name="valid_budget_exposure"))
    op.create_table("work_items", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("workflow_id", sa.String(64), sa.ForeignKey("creation_workflows.id"), nullable=False), sa.Column("budget_id", sa.String(64), sa.ForeignKey("execution_budgets.id"), nullable=False), sa.Column("phase", sa.String(20), nullable=False), sa.Column("offset", sa.Integer(), nullable=False), sa.Column("quantity", sa.Integer(), nullable=False), sa.Column("reserved", sa.Integer(), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("lease_token", sa.String(64), nullable=True), sa.Column("lease_expires", sa.Integer(), nullable=True), sa.Column("artifact_key", sa.String(300), nullable=True), sa.Column("artifact_digest", sa.String(64), nullable=True), sa.Column("receipt", sa.JSON(), nullable=True), sa.Column("issue", sa.String(300), nullable=True), sa.Column("created_at", sa.String(50), nullable=False), sa.UniqueConstraint("workflow_id", "phase", "offset"), sa.CheckConstraint('quantity > 0 AND reserved > 0 AND "offset" >= 0', name="valid_work_item"))
    op.create_index("ix_work_items_status", "work_items", ["status"])
    op.create_index("ix_work_items_recovery", "work_items", ["project_id", "status", "lease_expires"])
    op.create_index("ix_creation_workflows_project_created", "creation_workflows", ["project_id", "created_at"])
    op.create_index("ix_memberships_principal_project", "project_memberships", ["principal_id", "project_id"])
    for table in ("spec_versions", "creation_workflows", "execution_budgets", "work_items"):
        op.create_index(f"ix_{table}_project_id", table, ["project_id"])
        if op.get_bind().dialect.name == "postgresql":
            op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
            op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
            op.execute(f"""CREATE POLICY {table}_scope ON {table}
              USING (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))
              WITH CHECK (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))""")

def downgrade():
    raise RuntimeError("Destructive downgrade requires a reviewed recovery plan")
