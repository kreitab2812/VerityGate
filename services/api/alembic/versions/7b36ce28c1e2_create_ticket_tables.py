"""Bootstrap empty databases and preserve tables from pre-Alembic demos."""
from alembic import op
import sqlalchemy as sa

revision = "7b36ce28c1e2"
down_revision = "d51a0d37ecf6"


def upgrade():
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("attendees"):
        op.create_table(
            "attendees",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("name", sa.String, nullable=False, index=True),
            sa.Column("ticket_code", sa.String, unique=True, nullable=False, index=True),
            sa.Column("image_url", sa.String),
            sa.Column("is_checked_in", sa.Boolean),
            sa.Column("created_at", sa.DateTime),
        )
        op.create_index("ix_attendees_id", "attendees", ["id"])
    if not inspector.has_table("checkin_logs"):
        op.create_table(
            "checkin_logs",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("attendee_id", sa.Integer, sa.ForeignKey("attendees.id", ondelete="CASCADE")),
            sa.Column("check_time", sa.DateTime),
            sa.Column("status", sa.String, nullable=False),
            sa.Column("image_url", sa.String),
        )
        op.create_index("ix_checkin_logs_id", "checkin_logs", ["id"])
    else:
        columns = {c["name"]: c for c in inspector.get_columns("checkin_logs")}
        if not columns["attendee_id"]["nullable"]:
            with op.batch_alter_table("checkin_logs") as batch:
                batch.alter_column("attendee_id", existing_type=sa.Integer(), nullable=True)


def downgrade():
    raise RuntimeError("Tables may predate Alembic. Restore a database backup instead.")
