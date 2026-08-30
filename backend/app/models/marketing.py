import uuid
from datetime import date, datetime
from sqlalchemy import String, Integer, Numeric, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class MarketingSpend(Base):
    __tablename__ = "marketing_spend"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    spend_date: Mapped[date] = mapped_column(Date, nullable=False)
    channel: Mapped[str] = mapped_column(String(50), nullable=False)
    region: Mapped[str] = mapped_column(String(50), nullable=False)
    campaign_id: Mapped[str] = mapped_column(String(50), nullable=False)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    spend_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    attributed_revenue: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    attributed_orders: Mapped[int] = mapped_column(Integer, default=0)
    roas: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    scenario_tag: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source_batch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
