"""Add cantidad_entregada and lotes_utilizados to requisicion_detalles

Revision ID: 20260225_add_requisicion_detalle_cols
Revises: 66490d5ab7df
Create Date: 2026-02-25 10:30:00
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20260225_add_requisicion_detalle_cols"
down_revision = "66490d5ab7df"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Use batch_alter_table for SQLite compatibility
    with op.batch_alter_table("requisicion_detalles", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "cantidad_entregada", sa.Float(), nullable=True, server_default="0"
            )
        )
        batch_op.add_column(sa.Column("lotes_utilizados", sa.Text(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("requisicion_detalles", schema=None) as batch_op:
        batch_op.drop_column("lotes_utilizados")
        batch_op.drop_column("cantidad_entregada")
