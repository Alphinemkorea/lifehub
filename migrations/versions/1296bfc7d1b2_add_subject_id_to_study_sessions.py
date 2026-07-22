"""Add subject_id to study sessions

Revision ID: 1296bfc7d1b2
Revises: 175e9dbec2ae
Create Date: 2026-07-17 13:16:05.949056
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "1296bfc7d1b2"
down_revision = "175e9dbec2ae"
branch_labels = None
depends_on = None


def upgrade():
    # subjects table already exists, so do NOT create it again

    with op.batch_alter_table("study_sessions") as batch_op:
        batch_op.add_column(
            sa.Column("subject_id", sa.Integer(), nullable=True)
        )

        batch_op.create_index(
            "ix_study_sessions_subject_id",
            ["subject_id"],
            unique=False,
        )

        batch_op.create_foreign_key(
            "fk_study_sessions_subject_id",
            "subjects",
            ["subject_id"],
            ["id"],
        )

        batch_op.drop_column("subject")


def downgrade():
    with op.batch_alter_table("study_sessions") as batch_op:
        batch_op.add_column(
            sa.Column("subject", sa.String(length=100), nullable=False)
        )

        batch_op.drop_constraint(
            "fk_study_sessions_subject_id",
            type_="foreignkey",
        )

        batch_op.drop_index("ix_study_sessions_subject_id")

        batch_op.drop_column("subject_id")

    op.drop_table("subjects")