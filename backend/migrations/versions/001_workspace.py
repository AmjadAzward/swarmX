"""Introduce the workspace store, adopting databases initialized by the API."""

import sqlalchemy as sa
from alembic import op

revision = "001_workspace"
down_revision = None


def upgrade():
    inspect = sa.inspect(op.get_bind())
    if not inspect.has_table("records"):
        op.create_table(
            "records",
            sa.Column("workspace", sa.String, primary_key=True),
            sa.Column("kind", sa.String, primary_key=True),
            sa.Column("id", sa.String, primary_key=True),
            sa.Column("data", sa.JSON, nullable=False),
            sa.Column("sequence", sa.BigInteger),
        )
        op.create_index("ix_records_sequence", "records", ["sequence"])
    elif {c["name"] for c in inspect.get_columns("records")} != {
        "workspace",
        "kind",
        "id",
        "data",
        "sequence",
    }:
        raise RuntimeError("Unexpected records table")
    op.create_index("ix_workspace_history", "records", ["workspace", "kind", "sequence"])


def downgrade():
    op.drop_index("ix_workspace_history", table_name="records")
