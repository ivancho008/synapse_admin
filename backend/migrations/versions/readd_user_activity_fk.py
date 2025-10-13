"""readd user_activity fk and index

Revision ID: readd_user_activity_fk
Revises: 3b0a38c23382
Create Date: 2025-10-13 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'readd_user_activity_fk'
down_revision = '3b0a38c23382'
branch_labels = None
depends_on = None


def upgrade():
    # Create index (if not exists) and foreign key from user_activity.user_id -> usuario.id_usuario
    conn = op.get_bind()
    inspector = None
    try:
        from sqlalchemy import inspect
        inspector = inspect(conn)
    except Exception:
        inspector = None

    existing_indexes = set()
    if inspector is not None:
        try:
            existing_indexes = {idx['name'] for idx in inspector.get_indexes('user_activity')}
        except Exception:
            existing_indexes = set()

    if 'idx_user_activity_user_id' not in existing_indexes:
        op.create_index('idx_user_activity_user_id', 'user_activity', ['user_id'], unique=False)

    # create FK with explicit name
    try:
        op.create_foreign_key('fk_user_activity_user_id', 'user_activity', 'usuario', ['user_id'], ['id_usuario'])
    except Exception:
        # best-effort: ignore if it already exists
        pass


def downgrade():
    # drop fk then index
    try:
        with op.batch_alter_table('user_activity', schema=None) as batch_op:
            batch_op.drop_constraint('fk_user_activity_user_id', type_='foreignkey')
    except Exception:
        pass
    try:
        op.drop_index('idx_user_activity_user_id', table_name='user_activity')
    except Exception:
        pass
