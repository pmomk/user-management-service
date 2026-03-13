"""users organization_id ondelete set null

Revision ID: b6f2f6cc031b
Revises: 6d2c1866e4da
Create Date: 2026-03-12
"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "b6f2f6cc031b"
down_revision = "6d2c1866e4da"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("users_organization_id_fkey", "users", type_="foreignkey")
    op.create_foreign_key(
        "users_organization_id_fkey",
        "users",
        "organizations",
        ["organization_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("users_organization_id_fkey", "users", type_="foreignkey")
    op.create_foreign_key(
        "users_organization_id_fkey",
        "users",
        "organizations",
        ["organization_id"],
        ["id"],
    )