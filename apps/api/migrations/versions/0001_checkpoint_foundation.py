"""Initial project/checkpoint foundation; PostgreSQL deployment unqualified."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Frozen schema: later ORM edits must not rewrite historical migrations.
    op.create_table("accounts", sa.Column("id", sa.String(64), primary_key=True), sa.Column("name", sa.String(100), nullable=False))
    op.create_table("principals", sa.Column("id", sa.String(64), primary_key=True), sa.Column("account_id", sa.String(64), sa.ForeignKey("accounts.id"), nullable=False), sa.Column("issuer", sa.String(200), nullable=False), sa.Column("subject", sa.String(200), nullable=False), sa.UniqueConstraint("issuer", "subject"))
    op.create_table("projects", sa.Column("id", sa.String(64), primary_key=True), sa.Column("account_id", sa.String(64), sa.ForeignKey("accounts.id"), nullable=False), sa.Column("title", sa.String(100), nullable=False), sa.Column("goal", sa.String(3000), nullable=False), sa.Column("family", sa.String(100), nullable=False), sa.Column("mode", sa.String(20), nullable=False), sa.Column("head", sa.String(64), nullable=True), sa.Column("revision", sa.Integer(), nullable=False))
    op.create_index("ix_projects_account_id", "projects", ["account_id"])
    op.create_table("project_memberships", sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), primary_key=True), sa.Column("principal_id", sa.String(64), sa.ForeignKey("principals.id"), primary_key=True), sa.Column("role", sa.String(20), nullable=False))
    op.create_table("checkpoints", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("parent_id", sa.String(64), nullable=True), sa.Column("sequence", sa.Integer(), nullable=False), sa.Column("digest", sa.String(64), nullable=False), sa.Column("row_count", sa.Integer(), nullable=False), sa.Column("artifact_key", sa.String(300), nullable=False), sa.Column("created_at", sa.String(50), nullable=False), sa.Column("evidence_class", sa.String(50), nullable=False), sa.UniqueConstraint("project_id", "sequence"))
    op.create_index("ix_checkpoints_project_id", "checkpoints", ["project_id"])
    op.create_table("improvements", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("base_id", sa.String(64), sa.ForeignKey("checkpoints.id"), nullable=False), sa.Column("revision", sa.Integer(), nullable=False), sa.Column("status", sa.String(40), nullable=False), sa.Column("report", sa.JSON(), nullable=False), sa.Column("changes", sa.JSON(), nullable=False), sa.Column("checks", sa.JSON(), nullable=True), sa.Column("digest", sa.String(64), nullable=False), sa.Column("result_id", sa.String(64), nullable=True), sa.Column("created_at", sa.String(50), nullable=False))
    op.create_index("ix_improvements_project_id", "improvements", ["project_id"])
    op.create_table("commands", sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), primary_key=True), sa.Column("key", sa.String(100), primary_key=True), sa.Column("digest", sa.String(64), nullable=False), sa.Column("result", sa.JSON(), nullable=False))
    op.create_table("outbox", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False), sa.Column("kind", sa.String(80), nullable=False), sa.Column("payload", sa.JSON(), nullable=False), sa.Column("projected", sa.Boolean(), nullable=False))
    op.create_index("ix_outbox_project_id", "outbox", ["project_id"])
    if op.get_bind().dialect.name != "postgresql":
        return
    # No role/user creation or production GRANT is performed by this migration.
    # Use separate migration owner and NOBYPASSRLS runtime roles when qualifying.
    op.execute("ALTER TABLE projects ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE projects FORCE ROW LEVEL SECURITY")
    op.execute("""CREATE POLICY projects_scope ON projects USING (
      account_id = current_setting('app.account_id', true)
      AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id=projects.id
      AND m.principal_id=current_setting('app.principal_id', true)))
      WITH CHECK (account_id=current_setting('app.account_id', true))""")
    # Membership lookup is nonrecursive. New project membership is created only
    # by the server command after verifying the mapped principal/account.
    op.execute("ALTER TABLE project_memberships ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE project_memberships FORCE ROW LEVEL SECURITY")
    op.execute("""CREATE POLICY memberships_scope ON project_memberships
      USING (principal_id=current_setting('app.principal_id', true))
      WITH CHECK (principal_id=current_setting('app.principal_id', true))""")
    for table in ["checkpoints", "improvements", "commands", "outbox"]:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(f"""CREATE POLICY {table}_scope ON {table}
          USING (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))
          WITH CHECK (EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id))""")

def downgrade():
    raise RuntimeError("Destructive downgrade is intentionally unavailable; use a reviewed recovery plan.")
