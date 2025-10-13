"""add_user_activity_table

Revision ID: add_user_activity_table
Revises: f17d5589d93e
Create Date: 2025-10-12 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_user_activity_table'
down_revision = 'f17d5589d93e'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('user_activity',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('action_type', sa.String(50), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('ip_address', sa.String(45)),
        sa.Column('user_agent', sa.String(255)),
        sa.Column('session_id', sa.String(100)),
        sa.Column('details', sa.JSON()),
        sa.ForeignKeyConstraint(['user_id'], ['usuario.id_usuario']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_user_activity_user_id', 'user_activity', ['user_id'])
    op.create_index('idx_user_activity_timestamp', 'user_activity', ['timestamp'])


def downgrade():
    try:
        op.drop_index('idx_user_activity_timestamp')
    except Exception:
        pass
    try:
        op.drop_index('idx_user_activity_user_id')
    except Exception:
        pass
    try:
        op.drop_table('user_activity')
    except Exception:
        pass