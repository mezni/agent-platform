"""Initial empty schema foundation.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-31
"""

from collections.abc import Sequence

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Intentionally empty. Business tables will be added in later increments.
    pass


def downgrade() -> None:
    # No application schema has been created by this revision.
    pass
