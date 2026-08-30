import uuid
from datetime import datetime
from sqlalchemy import String, Numeric, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class Driver(Base):
    __tablename__ = "drivers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("incidents.id"), nullable=False)
    driver_dimension: Mapped[str] = mapped_column(String(100), nullable=False)
    driver_value: Mapped[str] = mapped_column(String(200), nullable=False)
    contribution_pct: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    contribution_abs: Mapped[float] = mapped_column(Numeric(16, 2), nullable=False)
    analysis_method: Mapped[str] = mapped_column(String(30), nullable=False)
    statistical_significance: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    confidence_contribution: Mapped[float | None] = mapped_column(Numeric(5, 3), nullable=True)
    shap_value: Mapped[float | None] = mapped_column(Numeric(12, 6), nullable=True)
    feature_importance_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    method_count: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
