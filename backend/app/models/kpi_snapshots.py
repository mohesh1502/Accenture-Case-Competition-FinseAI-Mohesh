import uuid
from datetime import datetime
from sqlalchemy import String, Numeric, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class KPISnapshot(Base):
    __tablename__ = "kpi_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    kpi_id: Mapped[str] = mapped_column(String(50), ForeignKey("kpi_definitions.kpi_id"), nullable=False)
    snapshot_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    grain: Mapped[str] = mapped_column(String(20), default="daily")
    region: Mapped[str | None] = mapped_column(String(50), nullable=True)
    channel: Mapped[str | None] = mapped_column(String(50), nullable=True)
    value: Mapped[float] = mapped_column(Numeric(16, 4), nullable=False)
    comparison_value: Mapped[float | None] = mapped_column(Numeric(16, 4), nullable=True)
    pct_change: Mapped[float | None] = mapped_column(Numeric(10, 4), nullable=True)
    abs_change: Mapped[float | None] = mapped_column(Numeric(16, 4), nullable=True)
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False)
    anomaly_score: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Numeric(5, 3), nullable=True)
    computed_by: Mapped[str] = mapped_column(String(20), default="sql")
    scenario_tag: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
