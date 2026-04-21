"""create issue_entries table

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    issue_severity = sa.Enum("Low", "Medium", "High", "Critical", name="issue_severity")
    issue_status = sa.Enum("Open", "InProgress", "Resolved", "Closed", name="issue_status")

    op.create_table(
        "issue_entries",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", issue_severity, nullable=False),
        sa.Column("status", issue_status, nullable=True),
        sa.Column("resolution_notes", sa.Text(), nullable=True),
        sa.Column("is_deleted", sa.Boolean(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_issue_entries_user_id"), "issue_entries", ["user_id"])
    op.create_index(op.f("ix_issue_entries_date"), "issue_entries", ["date"])


def downgrade() -> None:
    op.drop_index(op.f("ix_issue_entries_date"), table_name="issue_entries")
    op.drop_index(op.f("ix_issue_entries_user_id"), table_name="issue_entries")
    op.drop_table("issue_entries")
    sa.Enum(name="issue_severity").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="issue_status").drop(op.get_bind(), checkfirst=True)
