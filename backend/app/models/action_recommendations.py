import uuid
from datetime import datetime
from sqlalchemy import String, Numeric, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSON
from app.database import Base


class ActionRecommendation(Base):
    __tablename__ = "action_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("incidents.id"), nullable=False)
    driver_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("drivers.id"), nullable=True)
    lever: Mapped[str] = mapped_column(String(100), nullable=False)
    action_text: Mapped[str] = mapped_column(Text, nullable=False)
    action_type: Mapped[str] = mapped_column(String(20), default="immediate")
    owner_role: Mapped[str] = mapped_column(String(50), nullable=False)
    owner_contact: Mapped[str | None] = mapped_column(String(200), nullable=True)
    priority_score: Mapped[float] = mapped_column(Numeric(5, 3), default=0.5)
    monitoring_kpis: Mapped[list] = mapped_column(JSON, default=list)
    estimated_impact_text: Mapped[str | None] = mapped_column(String(500), nullable=True)
    generated_by: Mapped[str] = mapped_column(String(20), default="rule_engine")
    accepted: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
