"""Initial schema — all tables

Revision ID: 001
Revises:
Create Date: 2026-08-24
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSON

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # users
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(30), nullable=False),
        sa.Column("region", sa.String(100), nullable=True),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("last_login", sa.DateTime, nullable=True),
    )

    # kpi_definitions
    op.create_table(
        "kpi_definitions",
        sa.Column("kpi_id", sa.String(50), primary_key=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("formula_sql", sa.Text, nullable=False),
        sa.Column("grain_default", sa.String(20)),
        sa.Column("numerator_source", sa.String(50), nullable=False),
        sa.Column("denominator_source", sa.String(50), nullable=True),
        sa.Column("owner_team", sa.String(100), nullable=False),
        sa.Column("owner_contact", sa.String(255), nullable=False),
        sa.Column("freshness_sla_minutes", sa.Integer),
        sa.Column("material_threshold_pct", sa.Numeric(8, 4)),
        sa.Column("statistical_threshold_sigma", sa.Numeric(4, 2)),
        sa.Column("drivers", JSON),
        sa.Column("access_roles", JSON),
        sa.Column("is_active", sa.Boolean),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    # orders
    op.create_table(
        "orders",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("order_id", sa.String(50), nullable=False, unique=True),
        sa.Column("order_date", sa.DateTime, nullable=False),
        sa.Column("region", sa.String(50), nullable=False),
        sa.Column("channel", sa.String(20), nullable=False),
        sa.Column("device_type", sa.String(20), nullable=False),
        sa.Column("product_id", sa.String(50), nullable=False),
        sa.Column("product_category", sa.String(100), nullable=False),
        sa.Column("quantity", sa.Integer, nullable=False),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("cogs", sa.Numeric(10, 2), nullable=False),
        sa.Column("discount_amount", sa.Numeric(10, 2), default=0),
        sa.Column("revenue", sa.Numeric(14, 2), nullable=False),
        sa.Column("gross_margin", sa.Numeric(14, 2), nullable=False),
        sa.Column("customer_id", sa.String(50), nullable=False),
        sa.Column("is_new_customer", sa.Boolean, default=False),
        sa.Column("is_cancelled", sa.Boolean, default=False),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("ingested_at", sa.DateTime),
        sa.Column("source_batch_id", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_orders_order_date", "orders", ["order_date"])
    op.create_index("ix_orders_region", "orders", ["region"])
    op.create_index("ix_orders_channel", "orders", ["channel"])
    op.create_index("ix_orders_scenario_tag", "orders", ["scenario_tag"])

    # web_analytics
    op.create_table(
        "web_analytics",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("event_date", sa.Date, nullable=False),
        sa.Column("event_hour", sa.Integer, nullable=False),
        sa.Column("region", sa.String(50), nullable=False),
        sa.Column("channel", sa.String(50), nullable=False),
        sa.Column("device_type", sa.String(20), nullable=False),
        sa.Column("sessions", sa.Integer, default=0),
        sa.Column("page_views", sa.Integer, default=0),
        sa.Column("add_to_cart_events", sa.Integer, default=0),
        sa.Column("checkout_starts", sa.Integer, default=0),
        sa.Column("conversions", sa.Integer, default=0),
        sa.Column("conversion_rate", sa.Numeric(8, 6), default=0),
        sa.Column("bounce_rate", sa.Numeric(6, 4), default=0),
        sa.Column("avg_session_duration_seconds", sa.Integer, default=0),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("ingested_at", sa.DateTime),
        sa.Column("source_batch_id", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_web_analytics_event_date", "web_analytics", ["event_date"])
    op.create_index("ix_web_analytics_region", "web_analytics", ["region"])

    # inventory
    op.create_table(
        "inventory",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("snapshot_date", sa.Date, nullable=False),
        sa.Column("product_id", sa.String(50), nullable=False),
        sa.Column("product_name", sa.String(200), nullable=False),
        sa.Column("product_category", sa.String(100), nullable=False),
        sa.Column("region", sa.String(50), nullable=False),
        sa.Column("warehouse_id", sa.String(50), nullable=False),
        sa.Column("quantity_on_hand", sa.Integer, default=0),
        sa.Column("quantity_reserved", sa.Integer, default=0),
        sa.Column("reorder_point", sa.Integer, default=0),
        sa.Column("is_stockout", sa.Boolean, default=False),
        sa.Column("days_of_supply", sa.Numeric(6, 1), default=0),
        sa.Column("launch_date", sa.Date, nullable=True),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("ingested_at", sa.DateTime),
        sa.Column("source_batch_id", UUID(as_uuid=True), nullable=True),
    )

    # marketing_spend
    op.create_table(
        "marketing_spend",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("spend_date", sa.Date, nullable=False),
        sa.Column("channel", sa.String(50), nullable=False),
        sa.Column("region", sa.String(50), nullable=False),
        sa.Column("campaign_id", sa.String(50), nullable=False),
        sa.Column("impressions", sa.Integer, default=0),
        sa.Column("clicks", sa.Integer, default=0),
        sa.Column("spend_amount", sa.Numeric(12, 2), default=0),
        sa.Column("attributed_revenue", sa.Numeric(14, 2), default=0),
        sa.Column("attributed_orders", sa.Integer, default=0),
        sa.Column("roas", sa.Numeric(8, 2), default=0),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("ingested_at", sa.DateTime),
        sa.Column("source_batch_id", UUID(as_uuid=True), nullable=True),
    )

    # kpi_snapshots
    op.create_table(
        "kpi_snapshots",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("kpi_id", sa.String(50), sa.ForeignKey("kpi_definitions.kpi_id"), nullable=False),
        sa.Column("snapshot_time", sa.DateTime, nullable=False),
        sa.Column("grain", sa.String(20)),
        sa.Column("region", sa.String(50), nullable=True),
        sa.Column("channel", sa.String(50), nullable=True),
        sa.Column("value", sa.Numeric(16, 4), nullable=False),
        sa.Column("comparison_value", sa.Numeric(16, 4), nullable=True),
        sa.Column("pct_change", sa.Numeric(10, 4), nullable=True),
        sa.Column("abs_change", sa.Numeric(16, 4), nullable=True),
        sa.Column("is_anomaly", sa.Boolean, default=False),
        sa.Column("anomaly_score", sa.Numeric(8, 4), nullable=True),
        sa.Column("confidence_score", sa.Numeric(5, 3), nullable=True),
        sa.Column("computed_by", sa.String(20), default="sql"),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("created_at", sa.DateTime),
    )
    op.create_index("ix_kpi_snapshots_kpi_id_time", "kpi_snapshots", ["kpi_id", "snapshot_time"])

    # incidents
    op.create_table(
        "incidents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("kpi_id", sa.String(50), sa.ForeignKey("kpi_definitions.kpi_id"), nullable=False),
        sa.Column("detected_at", sa.DateTime, nullable=False),
        sa.Column("resolved_at", sa.DateTime, nullable=True),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("movement_direction", sa.String(10), nullable=False),
        sa.Column("pct_change", sa.Numeric(10, 4), nullable=False),
        sa.Column("abs_impact", sa.Numeric(16, 2), nullable=False),
        sa.Column("period_start", sa.DateTime, nullable=True),
        sa.Column("period_end", sa.DateTime, nullable=True),
        sa.Column("status", sa.String(20), default="open"),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("snapshot_id", UUID(as_uuid=True), nullable=True),
    )

    # drivers
    op.create_table(
        "drivers",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("incident_id", UUID(as_uuid=True), sa.ForeignKey("incidents.id"), nullable=False),
        sa.Column("driver_dimension", sa.String(100), nullable=False),
        sa.Column("driver_value", sa.String(200), nullable=False),
        sa.Column("contribution_pct", sa.Numeric(10, 4), nullable=False),
        sa.Column("contribution_abs", sa.Numeric(16, 2), nullable=False),
        sa.Column("analysis_method", sa.String(30), nullable=False),
        sa.Column("statistical_significance", sa.Numeric(8, 4), nullable=True),
        sa.Column("confidence_contribution", sa.Numeric(5, 3), nullable=True),
        sa.Column("shap_value", sa.Numeric(12, 6), nullable=True),
        sa.Column("feature_importance_rank", sa.Integer, nullable=True),
        sa.Column("method_count", sa.Integer, default=1),
        sa.Column("created_at", sa.DateTime),
    )

    # evidence
    op.create_table(
        "evidence",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("incident_id", UUID(as_uuid=True), sa.ForeignKey("incidents.id"), nullable=False),
        sa.Column("driver_id", UUID(as_uuid=True), sa.ForeignKey("drivers.id"), nullable=True),
        sa.Column("evidence_type", sa.String(50), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("content_json", JSON, nullable=False),
        sa.Column("method_label", sa.String(50), nullable=False),
        sa.Column("source_tables", JSON),
        sa.Column("computed_at", sa.DateTime),
    )

    # data_source_status
    op.create_table(
        "data_source_status",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("source_name", sa.String(50), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime, nullable=True),
        sa.Column("expected_next_at", sa.DateTime, nullable=True),
        sa.Column("sla_minutes", sa.Integer),
        sa.Column("is_stale", sa.Boolean, default=False),
        sa.Column("staleness_minutes", sa.Integer, nullable=True),
        sa.Column("record_count_last_batch", sa.Integer, default=0),
        sa.Column("null_rate_pct", sa.Numeric(8, 4), default=0),
        sa.Column("duplicate_rate_pct", sa.Numeric(8, 4), default=0),
        sa.Column("range_violation_count", sa.Integer, default=0),
        sa.Column("scenario_tag", sa.String(50), nullable=True),
        sa.Column("checked_at", sa.DateTime),
    )

    # feedback
    op.create_table(
        "feedback",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("incident_id", UUID(as_uuid=True), sa.ForeignKey("incidents.id"), nullable=False),
        sa.Column("driver_id", UUID(as_uuid=True), sa.ForeignKey("drivers.id"), nullable=True),
        sa.Column("feedback_type", sa.String(50), nullable=False),
        sa.Column("corrected_driver", sa.String(200), nullable=True),
        sa.Column("corrected_cause", sa.Text, nullable=True),
        sa.Column("narrative_rating", sa.Integer, nullable=True),
        sa.Column("free_text", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime),
    )

    # action_recommendations
    op.create_table(
        "action_recommendations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("incident_id", UUID(as_uuid=True), sa.ForeignKey("incidents.id"), nullable=False),
        sa.Column("driver_id", UUID(as_uuid=True), sa.ForeignKey("drivers.id"), nullable=True),
        sa.Column("lever", sa.String(100), nullable=False),
        sa.Column("action_text", sa.Text, nullable=False),
        sa.Column("action_type", sa.String(20), default="immediate"),
        sa.Column("owner_role", sa.String(50), nullable=False),
        sa.Column("owner_contact", sa.String(200), nullable=True),
        sa.Column("priority_score", sa.Numeric(5, 3), default=0.5),
        sa.Column("monitoring_kpis", JSON),
        sa.Column("estimated_impact_text", sa.String(500), nullable=True),
        sa.Column("generated_by", sa.String(20), default="rule_engine"),
        sa.Column("accepted", sa.Boolean, nullable=True),
        sa.Column("created_at", sa.DateTime),
    )

    # audit_log
    op.create_table(
        "audit_log",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), nullable=True),
        sa.Column("session_id", sa.String(100), nullable=True),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("resource_type", sa.String(50), nullable=True),
        sa.Column("resource_id", sa.String(100), nullable=True),
        sa.Column("request_path", sa.String(500), nullable=True),
        sa.Column("http_method", sa.String(10), nullable=True),
        sa.Column("response_status", sa.Integer, nullable=True),
        sa.Column("llm_model", sa.String(100), nullable=True),
        sa.Column("llm_input_tokens", sa.Integer, nullable=True),
        sa.Column("llm_output_tokens", sa.Integer, nullable=True),
        sa.Column("llm_cached_tokens", sa.Integer, nullable=True),
        sa.Column("llm_cost_usd", sa.Numeric(12, 6), nullable=True),
        sa.Column("llm_purpose", sa.String(100), nullable=True),
        sa.Column("latency_ms", sa.Integer, nullable=True),
        sa.Column("ip_address", sa.String(50), nullable=True),
        sa.Column("user_agent", sa.Text, nullable=True),
        sa.Column("extra_context", JSON, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )
    op.create_index("ix_audit_log_event_type", "audit_log", ["event_type"])
    op.create_index("ix_audit_log_user_id", "audit_log", ["user_id"])
    op.create_index("ix_audit_log_created_at", "audit_log", ["created_at"])


def downgrade() -> None:
    op.drop_table("audit_log")
    op.drop_table("action_recommendations")
    op.drop_table("feedback")
    op.drop_table("data_source_status")
    op.drop_table("evidence")
    op.drop_table("drivers")
    op.drop_table("incidents")
    op.drop_table("kpi_snapshots")
    op.drop_table("marketing_spend")
    op.drop_table("inventory")
    op.drop_table("web_analytics")
    op.drop_table("orders")
    op.drop_table("kpi_definitions")
    op.drop_table("users")
