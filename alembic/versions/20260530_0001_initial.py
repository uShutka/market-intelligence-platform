"""Initial schema.

Revision ID: 20260530_0001
Revises:
Create Date: 2026-05-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260530_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("base_url", sa.String(length=500), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index(op.f("ix_sources_id"), "sources", ["id"], unique=False)
    op.create_index(op.f("ix_sources_type"), "sources", ["type"], unique=False)

    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("external_id", sa.String(length=120), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("normalized_name", sa.String(length=300), nullable=False),
        sa.Column("category", sa.String(length=120), nullable=False),
        sa.Column("brand", sa.String(length=120), nullable=True),
        sa.Column("url", sa.String(length=800), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id", "external_id", name="uq_products_source_external_id"),
    )
    op.create_index(op.f("ix_products_brand"), "products", ["brand"], unique=False)
    op.create_index(op.f("ix_products_category"), "products", ["category"], unique=False)
    op.create_index(op.f("ix_products_external_id"), "products", ["external_id"], unique=False)
    op.create_index(op.f("ix_products_id"), "products", ["id"], unique=False)
    op.create_index(op.f("ix_products_normalized_name"), "products", ["normalized_name"], unique=False)
    op.create_index(op.f("ix_products_source_id"), "products", ["source_id"], unique=False)

    op.create_table(
        "raw_product_snapshots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("external_id", sa.String(length=120), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("validation_status", sa.String(length=40), nullable=False),
        sa.Column("validation_errors", sa.Text(), nullable=True),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_raw_product_snapshots_collected_at"), "raw_product_snapshots", ["collected_at"], unique=False)
    op.create_index(op.f("ix_raw_product_snapshots_external_id"), "raw_product_snapshots", ["external_id"], unique=False)
    op.create_index(op.f("ix_raw_product_snapshots_id"), "raw_product_snapshots", ["id"], unique=False)
    op.create_index(op.f("ix_raw_product_snapshots_source_id"), "raw_product_snapshots", ["source_id"], unique=False)
    op.create_index(op.f("ix_raw_product_snapshots_validation_status"), "raw_product_snapshots", ["validation_status"], unique=False)

    op.create_table(
        "collection_runs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("items_collected", sa.Integer(), nullable=False),
        sa.Column("errors_count", sa.Integer(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_collection_runs_id"), "collection_runs", ["id"], unique=False)
    op.create_index(op.f("ix_collection_runs_source_id"), "collection_runs", ["source_id"], unique=False)
    op.create_index(op.f("ix_collection_runs_started_at"), "collection_runs", ["started_at"], unique=False)
    op.create_index(op.f("ix_collection_runs_status"), "collection_runs", ["status"], unique=False)

    op.create_table(
        "price_alerts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("alert_type", sa.String(length=80), nullable=False),
        sa.Column("old_value", sa.String(length=80), nullable=True),
        sa.Column("new_value", sa.String(length=80), nullable=True),
        sa.Column("change_percent", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_price_alerts_alert_type"), "price_alerts", ["alert_type"], unique=False)
    op.create_index(op.f("ix_price_alerts_created_at"), "price_alerts", ["created_at"], unique=False)
    op.create_index(op.f("ix_price_alerts_id"), "price_alerts", ["id"], unique=False)
    op.create_index(op.f("ix_price_alerts_product_id"), "price_alerts", ["product_id"], unique=False)

    op.create_table(
        "price_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("availability", sa.Boolean(), nullable=False),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_price_history_collected_at"), "price_history", ["collected_at"], unique=False)
    op.create_index(op.f("ix_price_history_id"), "price_history", ["id"], unique=False)
    op.create_index(op.f("ix_price_history_product_id"), "price_history", ["product_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_price_history_product_id"), table_name="price_history")
    op.drop_index(op.f("ix_price_history_id"), table_name="price_history")
    op.drop_index(op.f("ix_price_history_collected_at"), table_name="price_history")
    op.drop_table("price_history")
    op.drop_index(op.f("ix_price_alerts_product_id"), table_name="price_alerts")
    op.drop_index(op.f("ix_price_alerts_id"), table_name="price_alerts")
    op.drop_index(op.f("ix_price_alerts_created_at"), table_name="price_alerts")
    op.drop_index(op.f("ix_price_alerts_alert_type"), table_name="price_alerts")
    op.drop_table("price_alerts")
    op.drop_index(op.f("ix_collection_runs_status"), table_name="collection_runs")
    op.drop_index(op.f("ix_collection_runs_started_at"), table_name="collection_runs")
    op.drop_index(op.f("ix_collection_runs_source_id"), table_name="collection_runs")
    op.drop_index(op.f("ix_collection_runs_id"), table_name="collection_runs")
    op.drop_table("collection_runs")
    op.drop_index(op.f("ix_raw_product_snapshots_validation_status"), table_name="raw_product_snapshots")
    op.drop_index(op.f("ix_raw_product_snapshots_source_id"), table_name="raw_product_snapshots")
    op.drop_index(op.f("ix_raw_product_snapshots_id"), table_name="raw_product_snapshots")
    op.drop_index(op.f("ix_raw_product_snapshots_external_id"), table_name="raw_product_snapshots")
    op.drop_index(op.f("ix_raw_product_snapshots_collected_at"), table_name="raw_product_snapshots")
    op.drop_table("raw_product_snapshots")
    op.drop_index(op.f("ix_products_source_id"), table_name="products")
    op.drop_index(op.f("ix_products_normalized_name"), table_name="products")
    op.drop_index(op.f("ix_products_id"), table_name="products")
    op.drop_index(op.f("ix_products_external_id"), table_name="products")
    op.drop_index(op.f("ix_products_category"), table_name="products")
    op.drop_index(op.f("ix_products_brand"), table_name="products")
    op.drop_table("products")
    op.drop_index(op.f("ix_sources_type"), table_name="sources")
    op.drop_index(op.f("ix_sources_id"), table_name="sources")
    op.drop_table("sources")
