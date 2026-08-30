from datetime import datetime
from sqlalchemy import String, Integer, Numeric, Boolean, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSON
from app.database import Base


class KPIDefinition(Base):
    __tablename__ = "kpi_definitions"

    kpi_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    formula_sql: Mapped[str] = mapped_column(Text, nullable=False)
    grain_default: Mapped[str] = mapped_column(String(20), default="daily")
    numerator_source: Mapped[str] = mapped_column(String(50), nullable=False)
    denominator_source: Mapped[str | None] = mapped_column(String(50), nullable=True)
    owner_team: Mapped[str] = mapped_column(String(100), nullable=False)
    owner_contact: Mapped[str] = mapped_column(String(255), nullable=False)
    freshness_sla_minutes: Mapped[int] = mapped_column(Integer, default=60)
    material_threshold_pct: Mapped[float] = mapped_column(Numeric(8, 4), default=0.05)
    statistical_threshold_sigma: Mapped[float] = mapped_column(Numeric(4, 2), default=2.5)
    drivers: Mapped[dict] = mapped_column(JSON, default=list)
    access_roles: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
