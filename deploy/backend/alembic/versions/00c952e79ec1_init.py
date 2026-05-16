"""init

Revision ID: 00c952e79ec1
Revises: 
Create Date: 2026-05-11 23:01:12.243447

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '00c952e79ec1'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('questions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('type', sa.String(20), nullable=False, server_default='single'),
        sa.Column('category', sa.String(50), nullable=False, server_default='未分类'),
        sa.Column('stem', sa.String(2000), nullable=False),
        sa.Column('options', sa.JSON(), nullable=False, server_default='[]'),
        sa.Column('answer', sa.String(500), nullable=False, server_default=''),
        sa.Column('explanation', sa.String(2000), nullable=False, server_default=''),
        sa.Column('mastery', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_wrong', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('practiced', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_questions_category', 'questions', ['category'], unique=False)
    op.create_index('idx_questions_is_wrong', 'questions', ['is_wrong'], unique=False)
    op.create_index('idx_questions_type', 'questions', ['type'], unique=False)

    op.create_table('categories',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(50), nullable=False, unique=True),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('categories')
    op.drop_index('idx_questions_type', table_name='questions')
    op.drop_index('idx_questions_is_wrong', table_name='questions')
    op.drop_index('idx_questions_category', table_name='questions')
    op.drop_table('questions')
