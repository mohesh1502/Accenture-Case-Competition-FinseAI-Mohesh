"""Record data lineage as evidence rows."""
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.evidence import Evidence
from governance.kpi_contracts import load_contract


async def record_lineage(db: AsyncSession, incident_id, kpi_id: str):
    """Write lineage evidence from the KPI contract."""
    try:
        contract = load_contract(kpi_id)
    except FileNotFoundError:
        return

    lineage = contract.get("lineage", {}).get("upstream", [])
    if not lineage:
        return

    db.add(Evidence(
        id=uuid.uuid4(),
        incident_id=incident_id,
        evidence_type="lineage",
        title=f"Data lineage for {kpi_id}",
        content_json={
            "kpi_id": kpi_id,
            "formula": contract.get("formula", {}).get("expression", ""),
            "upstream": lineage,
        },
        method_label="Lineage",
        source_tables=[step.get("table", "") for step in lineage],
        computed_at=datetime.utcnow(),
    ))
    await db.commit()
