"""add post vector indexing metadata"""
from collections.abc import Sequence
from alembic import op
import sqlalchemy as sa

revision: str = "0002_post_indexing_foundation"
down_revision: str | None = "0001_naive_rag_categories_posts"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("naive_rag_posts", sa.Column("indexing_status", sa.String(length=20), server_default="not_indexed", nullable=False))
    op.add_column("naive_rag_posts", sa.Column("indexed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("naive_rag_posts", sa.Column("indexed_chunk_count", sa.Integer(), server_default="0", nullable=False))
    op.add_column("naive_rag_posts", sa.Column("indexed_content_hash", sa.String(length=64), nullable=True))
    op.add_column("naive_rag_posts", sa.Column("indexing_error", sa.Text(), nullable=True))
    op.create_check_constraint("ck_naive_rag_posts_indexing_status", "naive_rag_posts", "indexing_status IN ('not_indexed', 'indexing', 'indexed', 'outdated', 'failed')")
    op.create_check_constraint("ck_naive_rag_posts_indexed_chunk_count", "naive_rag_posts", "indexed_chunk_count >= 0")
    op.create_index("ix_naive_rag_posts_indexing_status", "naive_rag_posts", ["indexing_status"])


def downgrade() -> None:
    op.drop_index("ix_naive_rag_posts_indexing_status", table_name="naive_rag_posts")
    op.drop_constraint("ck_naive_rag_posts_indexed_chunk_count", "naive_rag_posts", type_="check")
    op.drop_constraint("ck_naive_rag_posts_indexing_status", "naive_rag_posts", type_="check")
    op.drop_column("naive_rag_posts", "indexing_error")
    op.drop_column("naive_rag_posts", "indexed_content_hash")
    op.drop_column("naive_rag_posts", "indexed_chunk_count")
    op.drop_column("naive_rag_posts", "indexed_at")
    op.drop_column("naive_rag_posts", "indexing_status")
