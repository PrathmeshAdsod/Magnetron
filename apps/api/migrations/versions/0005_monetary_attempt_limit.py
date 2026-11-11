"""Bound free/zero-cost attempts independently of monetary exposure."""
from alembic import op
import sqlalchemy as sa
revision="0005"
down_revision="0004"
branch_labels=None
depends_on=None


def upgrade():
    with op.batch_alter_table('money_grants') as batch:
        batch.add_column(sa.Column('attempt_ceiling',sa.Integer(),nullable=False,server_default='1'))
        batch.add_column(sa.Column('attempts_admitted',sa.Integer(),nullable=False,server_default='0'))
        batch.create_check_constraint('money_attempt_ceiling','attempt_ceiling >= 1 AND attempts_admitted >= 0 AND attempts_admitted <= attempt_ceiling')


def downgrade():
    raise RuntimeError('Destructive downgrade requires reviewed recovery')
