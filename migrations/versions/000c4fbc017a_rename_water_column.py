"""Rename water column

Revision ID: 000c4fbc017a
Revises: 5895d823a5b7
Create Date: 2026-07-22 02:11:56.324150

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "000c4fbc017a"
down_revision = "5895d823a5b7"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("water_logs") as batch_op:
        batch_op.alter_column(
            "glasses",
            new_column_name="amount",
            existing_type=sa.Integer(),
            type_=sa.Float(),
            existing_nullable=False,
        )


def downgrade():
    with op.batch_alter_table("water_logs") as batch_op:
        batch_op.alter_column(
            "amount",
            new_column_name="glasses",
            existing_type=sa.Float(),
            type_=sa.Integer(),
            existing_nullable=False,
        )