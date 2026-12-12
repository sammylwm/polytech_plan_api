import sqlalchemy as sa
from alembic import op

revision = "d864ea953c21"
down_revision = "a2b8854d4df6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("deadlines", sa.Column("teacher_id", sa.String(64), nullable=True))


def downgrade() -> None:
    op.drop_column("deadlines", "teacher_id")
