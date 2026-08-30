"""Check freshness of all data sources against their SLA."""
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.data_source_status import DataSourceStatus
from app.models.kpi_definitions import KPIDefinition
from analytics.pipeline.ingestion_simulator import get_latest_batch_stats


@dataclass
class FreshnessResult:
    source_name: str
    is_stale: bool
    staleness_minutes: int
    sla_minutes: int
    null_rate_pct: float
    record_count: int
    last_ingested_at: datetime | None


async def check_all_sources(db: AsyncSession) -> list[FreshnessResult]:
    """Check freshness of all 4 data sources and write updated status rows."""
    sources = {
        "orders": 30,
        "web_analytics": 60,
        "inventory": 1440,
        "marketing_spend": 1440,
    }
    results = []
    now = datetime.utcnow()

    for source_name, default_sla in sources.items():
        stats = await get_latest_batch_stats(db, source_name)
        staleness = int(stats.freshness_minutes) if stats.freshness_minutes else 0
        is_stale = staleness > default_sla

        result = FreshnessResult(
            source_name=source_name,
            is_stale=is_stale,
            staleness_minutes=staleness,
            sla_minutes=default_sla,
            null_rate_pct=stats.null_rate_pct,
            record_count=stats.record_count,
            last_ingested_at=stats.latest_record_at,
        )
        results.append(result)

        # Also check scenario-tagged overrides
        override_result = await db.execute(
            select(DataSourceStatus)
            .where(DataSourceStatus.source_name == source_name, DataSourceStatus.scenario_tag.isnot(None))
            .order_by(desc(DataSourceStatus.checked_at))
            .limit(1)
        )
        override = override_result.scalar_one_or_none()
        if override and override.is_stale:
            result.is_stale = True
            result.staleness_minutes = override.staleness_minutes or staleness
            result.null_rate_pct = max(result.null_rate_pct, float(override.null_rate_pct or 0))

        # Write updated status
        db.add(DataSourceStatus(
            id=uuid.uuid4(),
            source_name=source_name,
            last_ingested_at=stats.latest_record_at,
            expected_next_at=(stats.latest_record_at + timedelta(minutes=default_sla)) if stats.latest_record_at else None,
            sla_minutes=default_sla,
            is_stale=result.is_stale,
            staleness_minutes=result.staleness_minutes,
            record_count_last_batch=stats.record_count,
            null_rate_pct=result.null_rate_pct,
            checked_at=now,
        ))

    await db.commit()
    return results
