"""create naive rag categories and posts

Revision ID: 0001_naive_rag_categories_posts
Revises:
"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_naive_rag_categories_posts"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "naive_rag_categories",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index("ix_naive_rag_categories_name", "naive_rag_categories", ["name"], unique=False)
    op.create_index("ix_naive_rag_categories_slug", "naive_rag_categories", ["slug"], unique=False)
    op.create_table(
        "naive_rag_posts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("excerpt", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="draft", nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint("status IN ('draft', 'published')", name="ck_naive_rag_posts_status"),
        sa.ForeignKeyConstraint(["category_id"], ["naive_rag_categories.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index("ix_naive_rag_posts_category_id", "naive_rag_posts", ["category_id"], unique=False)
    op.create_index("ix_naive_rag_posts_title", "naive_rag_posts", ["title"], unique=False)
    op.create_index("ix_naive_rag_posts_slug", "naive_rag_posts", ["slug"], unique=False)
    op.create_index("ix_naive_rag_posts_status", "naive_rag_posts", ["status"], unique=False)
    op.create_index("ix_naive_rag_posts_category_status", "naive_rag_posts", ["category_id", "status"], unique=False)
    op.create_index("ix_naive_rag_posts_created_at", "naive_rag_posts", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_naive_rag_posts_created_at", table_name="naive_rag_posts")
    op.drop_index("ix_naive_rag_posts_category_status", table_name="naive_rag_posts")
    op.drop_index("ix_naive_rag_posts_status", table_name="naive_rag_posts")
    op.drop_index("ix_naive_rag_posts_slug", table_name="naive_rag_posts")
    op.drop_index("ix_naive_rag_posts_title", table_name="naive_rag_posts")
    op.drop_index("ix_naive_rag_posts_category_id", table_name="naive_rag_posts")
    op.drop_table("naive_rag_posts")
    op.drop_index("ix_naive_rag_categories_slug", table_name="naive_rag_categories")
    op.drop_index("ix_naive_rag_categories_name", table_name="naive_rag_categories")
    op.drop_table("naive_rag_categories")
