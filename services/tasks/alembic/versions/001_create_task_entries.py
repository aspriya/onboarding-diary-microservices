"""create task entries table

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "task_entries",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "category",
            sa.Enum(
                "Learning", "Setup", "Meeting", "Documentation", "Development", "Other",
                name="task_category",
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum("NotStarted", "InProgress", "Completed", "Blocked", name="task_status"),
            server_default="NotStarted",
        ),
        sa.Column(
            "priority",
            sa.Enum("Low", "Medium", "High", "Critical", name="priority_enum"),
            server_default="Medium",
        ),
        sa.Column("is_deleted", sa.Boolean(), server_default=sa.text("false")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_task_entries_user_id"), "task_entries", ["user_id"])
    op.create_index(op.f("ix_task_entries_date"), "task_entries", ["date"])


def downgrade() -> None:
    op.drop_index(op.f("ix_task_entries_date"), table_name="task_entries")
    op.drop_index(op.f("ix_task_entries_user_id"), table_name="task_entries")
    op.drop_table("task_entries")
    op.execute("DROP TYPE IF EXISTS task_category")
    op.execute("DROP TYPE IF EXISTS task_status")
    op.execute("DROP TYPE IF EXISTS priority_enum")
