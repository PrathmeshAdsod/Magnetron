"""Invitation, dispatch, currency exposure and append-only research authority."""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def scoped():
    return [sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), sa.ForeignKey("projects.id"), nullable=False)]


def col(name, kind, nullable=False):
    return sa.Column(name, kind, nullable=nullable)


def upgrade():
    op.create_table("project_invitations", *scoped(), col("token_hash", sa.String(64)), col("email", sa.String(254)), col("role", sa.String(20)),
        sa.Column("invited_by", sa.String(64), sa.ForeignKey("principals.id"), nullable=False), col("expires_at", sa.Integer()), col("status", sa.String(20)),
        col("accepted_by", sa.String(64), True), col("created_at", sa.String(50)), sa.UniqueConstraint("token_hash"), sa.CheckConstraint("role IN ('editor','viewer')", name="invitation_role"))
    op.create_table("task_deliveries", *scoped(), sa.Column("event_id", sa.String(64), sa.ForeignKey("outbox.id"), nullable=False),
        sa.Column("operation_id", sa.String(64), sa.ForeignKey("work_items.id"), nullable=False), col("envelope_digest", sa.String(64)), col("state", sa.String(20)),
        col("generation", sa.Integer()), col("lease_token", sa.String(64), True), col("lease_until", sa.Integer(), True), col("remote_name", sa.String(500), True), col("attempts", sa.Integer()), sa.UniqueConstraint("event_id"))
    op.create_index("ix_delivery_recovery", "task_deliveries", ["project_id", "state", "lease_until"])
    op.create_table("money_grants", *scoped(), sa.Column("authorized_by", sa.String(64), sa.ForeignKey("principals.id"), nullable=False),
        col("binding_digest", sa.String(64)), col("currency", sa.String(3)), col("ceiling_micros", sa.BigInteger()), col("reserved_micros", sa.BigInteger()),
        col("spent_micros", sa.BigInteger()), col("status", sa.String(20)), col("expires_at", sa.Integer()),
        sa.CheckConstraint("ceiling_micros >= 0 AND reserved_micros >= 0 AND spent_micros >= 0 AND reserved_micros + spent_micros <= ceiling_micros", name="money_exposure"))
    op.create_table("money_attempts", *scoped(), sa.Column("grant_id", sa.String(64), sa.ForeignKey("money_grants.id"), nullable=False),
        col("request_digest", sa.String(64)), col("reserved_micros", sa.BigInteger()), col("actual_micros", sa.BigInteger(), True), col("status", sa.String(20)), col("receipt_digest", sa.String(64), True),
        sa.CheckConstraint("reserved_micros > 0 AND (actual_micros IS NULL OR (actual_micros >= 0 AND actual_micros <= reserved_micros))", name="money_attempt_amount"))
    op.create_table("research_records", *scoped(), col("sequence", sa.Integer()), col("kind", sa.String(40)), col("digest", sa.String(64)), col("payload", sa.JSON()),
        col("parent_id", sa.String(64), True), col("created_at", sa.String(50)), sa.UniqueConstraint("project_id", "sequence"))
    op.create_index("ix_research_kind", "research_records", ["project_id", "kind", "sequence"])
    for table in ("project_invitations", "task_deliveries", "money_grants", "money_attempts", "research_records"):
        op.create_index(f"ix_{table}_project_id", table, ["project_id"])
        if op.get_bind().dialect.name == "postgresql":
            op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
            op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
            scope=f"EXISTS (SELECT 1 FROM projects p WHERE p.id={table}.project_id)"
            if table != "research_records":
                scope+=f" AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id={table}.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role='owner')"
            check=scope
            if table=="money_attempts":
                check+=" AND EXISTS (SELECT 1 FROM money_grants g WHERE g.id=money_attempts.grant_id AND g.project_id=money_attempts.project_id)"
            if table=="task_deliveries":
                check+=" AND EXISTS (SELECT 1 FROM work_items w WHERE w.id=task_deliveries.operation_id AND w.project_id=task_deliveries.project_id) AND EXISTS (SELECT 1 FROM outbox o WHERE o.id=task_deliveries.event_id AND o.project_id=task_deliveries.project_id)"
            if table=="research_records":
                check+=f" AND EXISTS (SELECT 1 FROM project_memberships m WHERE m.project_id={table}.project_id AND m.principal_id=current_setting('app.principal_id',true) AND m.role IN ('owner','editor'))"
            op.execute(f"CREATE POLICY {table}_scope ON {table} USING ({scope}) WITH CHECK ({check})")
    # Identity acceptance requires a separate, reviewed management-role command.
    # No production role, BYPASSRLS, GRANT or bootstrap access is created here.


def downgrade():
    raise RuntimeError("Destructive downgrade requires a reviewed recovery plan")
