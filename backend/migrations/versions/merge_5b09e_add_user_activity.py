"""Merge revisions 5b09e4994d95 and add_user_activity_table

Revision ID: merge_5b09eadd
Revises: 5b09e4994d95, add_user_activity_table
Create Date: 2025-10-12 21:55:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'merge_5b09eadd'
down_revision = ('5b09e4994d95', 'add_user_activity_table')
branch_labels = None
depends_on = None


def upgrade():
    # This is a merge-only migration: no DB schema changes here.
    pass


def downgrade():
    # No-op downgrade because this migration only joins heads.
    pass
