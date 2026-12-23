"""Seed categories observed in the store's public listing photos.

Revision ID: ab12cd34ef56
Revises: d5618fd33a24
Create Date: 2026-12-23
"""
from alembic import op
import sqlalchemy as sa


revision = "ab12cd34ef56"
down_revision = "d5618fd33a24"
branch_labels = None
depends_on = None


CATEGORIES = (
    ("الأزياء والملابس", "ملابس وأزياء معروضة في متجر بنت الشام."),
    ("الأوشحة والأقمشة", "أوشحة وأقمشة بألوان متنوعة."),
    ("العطور", "عطور معروضة في متجر بنت الشام."),
    ("الساعات والإكسسوارات", "ساعات وإكسسوارات معروضة في المتجر."),
)


def upgrade():
    bind = op.get_bind()
    categories = sa.table(
        "categories",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("description", sa.Text),
        sa.column("image", sa.String),
    )
    for name, description in CATEGORIES:
        exists = bind.scalar(
            sa.select(categories.c.id)
            .where(categories.c.name == name)
            .limit(1)
        )
        if exists is None:
            op.bulk_insert(
                categories,
                [{"name": name, "description": description, "image": None}],
            )


def downgrade():
    categories = sa.table(
        "categories",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
    )
    products = sa.table(
        "products",
        sa.column("category_id", sa.Integer),
    )
    has_products = sa.exists(
        sa.select(1).select_from(products).where(
            products.c.category_id == categories.c.id
        )
    )
    op.execute(
        sa.delete(categories)
        .where(categories.c.name.in_([name for name, _ in CATEGORIES]))
        .where(sa.not_(has_products))
    )
