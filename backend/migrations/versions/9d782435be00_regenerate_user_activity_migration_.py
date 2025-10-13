"""Regenerate user activity migration correctly

Revision ID: 9d782435be00
Revises: readd_user_activity_fk
Create Date: 2025-10-13 13:37:01.616229

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '9d782435be00'
down_revision = 'readd_user_activity_fk'
branch_labels = None
depends_on = None


def upgrade():
    # ### Manually adjusted commands ###
    # 1. Drop the foreign key constraint first.
    op.drop_constraint('fk_user_activity_user_id', 'user_activity', type_='foreignkey')
    # 2. Now, drop the index.
    op.drop_index('idx_user_activity_user_id', table_name='user_activity')


def downgrade():
    # ### Manually adjusted commands ###
    # 1. Re-create the index first.
    op.create_index('idx_user_activity_user_id', 'user_activity', ['user_id'], unique=False)
    # 2. Re-create the foreign key constraint with the correct name.
    op.create_foreign_key('fk_user_activity_user_id', 'user_activity', 'usuario', ['user_id'], ['id'])
