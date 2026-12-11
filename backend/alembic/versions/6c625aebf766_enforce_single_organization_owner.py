
"""Enforce a single owner per organization."""

from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op

postgresql_where=sa.text("role = 'owner'"),

revision: str = "6c625aebf766"
down_revision: Union[str, None] = "074dd7fc0f5d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "uq_organization_single_owner",
        "organization_memberships",
        ["organization_id"],
        unique=True,
        postgresql_where=op.f("role = 'owner'"),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_organization_single_owner",
        table_name="organization_memberships",
    )
