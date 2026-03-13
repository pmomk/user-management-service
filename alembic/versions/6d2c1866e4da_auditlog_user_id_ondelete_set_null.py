"""auditlog user_id ondelete set null

Revision ID: 6d2c1866e4da
Revises: 0db100f39e11
Create Date: 2026-03-12
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "6d2c1866e4da"
down_revision = "0db100f39e11"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Ensure column is nullable (it already is in your test DB, but keep this for correctness)
    op.alter_column("audit_logs", "user_id", existing_type=sa.Uuid(), nullable=True)

    # Drop old FK and recreate with ON DELETE SET NULL
    op.drop_constraint("audit_logs_user_id_fkey", "audit_logs", type_="foreignkey")
    op.create_foreign_key(
        "audit_logs_user_id_fkey",
        "audit_logs",
        "users",
        ["user_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    # Revert FK back to no ondelete behavior
    op.drop_constraint("audit_logs_user_id_fkey", "audit_logs", type_="foreignkey")
    op.create_foreign_key(
        "audit_logs_user_id_fkey",
        "audit_logs",
        "users",
        ["user_id"],
        ["id"],
    )