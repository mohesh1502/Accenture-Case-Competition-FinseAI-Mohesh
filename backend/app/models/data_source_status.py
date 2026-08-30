import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Numeric, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class DataSourceStatus(Base):
    __tablename__ = "data_source_status"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_ingested_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    expected_next_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    sla_minutes: Mapped[int] = mapped_column(Integer, default=60)
    is_stale: Mapped[bool] = mapped_column(Boolean, default=False)
    staleness_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    record_count_last_batch: Mapped[int] = mapped_column(Integer, default=0)
    null_rate_pct: Mapped[float] = mapped_column(Numeric(8, 4), default=0)
    duplicate_rate_pct: Mapped[float] = mapped_column(Numeric(8, 4), default=0)
    range_violation_count: Mapped[int] = mapped_column(Integer, default=0)
    scenario_tag: Mapped[str | None] = mapped_column(String(50), nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
