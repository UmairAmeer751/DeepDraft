"""dataset tables

Revision ID: df2e95a267a4
Revises: 7b74c50fe0fd
Create Date: 2026-12-05 03:22:45.593053

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'df2e95a267a4'
down_revision: Union[str, Sequence[str], None] = '7b74c50fe0fd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'dataset_sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('platform', sa.String(length=20), nullable=True),
        sa.Column('access_method', sa.String(length=50), nullable=False),
        sa.Column('terms_basis', sa.Text(), nullable=False),
        sa.Column('approved_by', sa.String(length=100), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.CheckConstraint(
            "platform IS NULL OR platform IN ('linkedin','instagram','x')",
            name='ck_dataset_sources_platform',
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_table(
        'dataset_posts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('platform', sa.String(length=20), nullable=False),
        sa.Column('post_url', sa.Text(), nullable=True),
        sa.Column('platform_post_id', sa.String(length=100), nullable=True),
        sa.Column('account_name', sa.String(length=200), nullable=False),
        sa.Column('account_type', sa.String(length=50), nullable=True),
        sa.Column('follower_count', sa.Integer(), nullable=True),
        sa.Column('posted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('snapshot_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('likes', sa.Integer(), nullable=True),
        sa.Column('comments', sa.Integer(), nullable=True),
        sa.Column('shares', sa.Integer(), nullable=True),
        sa.Column('views', sa.Integer(), nullable=True),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('has_media', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('language_detected', sa.String(length=20), nullable=True),
        sa.Column('content_hash', sa.String(length=64), nullable=False),
        sa.Column('status', sa.String(length=20), server_default=sa.text("'raw'"), nullable=False),
        sa.Column('exclusion_reason', sa.String(length=200), nullable=True),
        sa.Column('collected_by', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("platform IN ('linkedin','instagram','x')", name='ck_dataset_posts_platform'),
        sa.CheckConstraint("status IN ('raw','clean','excluded')", name='ck_dataset_posts_status'),
        sa.ForeignKeyConstraint(['source_id'], ['dataset_sources.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('content_hash', name='uq_dataset_posts_content_hash'),
    )
    op.create_index(op.f('ix_dataset_posts_platform'), 'dataset_posts', ['platform'], unique=False)
    op.create_index(op.f('ix_dataset_posts_source_id'), 'dataset_posts', ['source_id'], unique=False)
    op.create_index(op.f('ix_dataset_posts_status'), 'dataset_posts', ['status'], unique=False)
    op.create_table(
        'annotations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dataset_post_id', sa.Integer(), nullable=False),
        sa.Column('annotator', sa.String(length=50), nullable=False),
        sa.Column('language_label', sa.String(length=20), nullable=False),
        sa.Column('content_type', sa.String(length=50), nullable=False),
        sa.Column('sentiment', sa.String(length=20), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint(
            "content_type IN ('promotional','informational','event','engagement_question','festive','hiring_corporate','other')",
            name='ck_annotations_content_type',
        ),
        sa.CheckConstraint(
            "language_label IN ('en','ur','roman_ur','mixed')",
            name='ck_annotations_language_label',
        ),
        sa.CheckConstraint(
            "sentiment IN ('positive','neutral','negative')",
            name='ck_annotations_sentiment',
        ),
        sa.ForeignKeyConstraint(['dataset_post_id'], ['dataset_posts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('dataset_post_id', 'annotator', name='uq_annotations_post_annotator'),
    )
    op.create_index(op.f('ix_annotations_dataset_post_id'), 'annotations', ['dataset_post_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_annotations_dataset_post_id'), table_name='annotations')
    op.drop_table('annotations')
    op.drop_index(op.f('ix_dataset_posts_status'), table_name='dataset_posts')
    op.drop_index(op.f('ix_dataset_posts_source_id'), table_name='dataset_posts')
    op.drop_index(op.f('ix_dataset_posts_platform'), table_name='dataset_posts')
    op.drop_table('dataset_posts')
    op.drop_table('dataset_sources')
