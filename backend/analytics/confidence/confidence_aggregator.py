"""
CRITICAL: 5-component weighted confidence score.

Drives abstention, narrative caveats, and all UI warning states.

Score thresholds:
  >= 0.75  →  Full narrative + root cause attribution
  0.50–0.74 →  Narrative with caveat, no definitive root cause
  < 0.50  →  ABSTENTION: withhold root cause, surface data quality issues only
"""
from dataclasses import dataclass, field
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.confidence import freshness_scorer, quality_scorer, agreement_scorer, sample_size_scorer
from analytics.pipeline.freshness_checker import check_all_sources


@dataclass
class ConfidenceResult:
    score: float
    components: dict[str, float]
    abstain: bool
    abstain_reason: str | None
    uses_peer_benchmark: bool
    data_quality_issues: list[str] = field(default_factory=list)


async def aggregate(db: AsyncSession, kpi_id: str,
                    method_count: int = 1,
                    product_id: str = None) -> ConfidenceResult:
    """Compute weighted composite confidence score."""
    # 1. Freshness
    source_statuses = await check_all_sources(db)
    fresh_score = freshness_scorer.score(source_statuses)

    # 2. Quality
    qual_score = quality_scorer.score(source_statuses)

    # 3. Agreement
    agree_score = await agreement_scorer.score(db, kpi_id)

    # 4. Sample size
    sample_score, uses_peer = await sample_size_scorer.score(db, kpi_id, product_id)

    # 5. Method consensus
    consensus_score = min(method_count / 3.0, 1.0)

    # Weighted composite
    overall = (
        0.30 * fresh_score +
        0.25 * qual_score +
        0.20 * agree_score +
        0.15 * sample_score +
        0.10 * consensus_score
    )
    overall = round(overall, 3)

    components = {
        "freshness": round(fresh_score, 4),
        "quality": round(qual_score, 4),
        "agreement": round(agree_score, 4),
        "sample_size": round(sample_score, 4),
        "method_consensus": round(consensus_score, 4),
    }

    # Build issues list
    issues = []
    for s in source_statuses:
        if s.is_stale:
            issues.append(f"{s.source_name} data is {s.staleness_minutes} min stale (SLA: {s.sla_minutes} min)")
        if s.null_rate_pct > 5.0:
            issues.append(f"{s.source_name} has {s.null_rate_pct:.1f}% null rate")

    if uses_peer:
        issues.append("Insufficient history — using peer/category benchmarks")

    # Abstention logic
    abstain = overall < 0.50
    abstain_reason = None
    if abstain:
        abstain_reason = (
            f"Confidence score {overall:.0%} is below threshold (50%). "
            f"Root cause attribution withheld. Issues: {'; '.join(issues) if issues else 'low overall confidence'}."
        )

    return ConfidenceResult(
        score=overall,
        components=components,
        abstain=abstain,
        abstain_reason=abstain_reason,
        uses_peer_benchmark=uses_peer,
        data_quality_issues=issues,
    )
