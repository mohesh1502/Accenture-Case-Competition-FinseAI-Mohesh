"""Resolve KPI names to SQL expressions using contracts."""
from governance.kpi_contracts import load_contract


def get_sql_expression(kpi_id: str) -> str:
    contract = load_contract(kpi_id)
    return contract.get("formula", {}).get("expression", "")


def get_source_table(kpi_id: str) -> str:
    contract = load_contract(kpi_id)
    return contract.get("formula", {}).get("source_table", "orders")


def get_dimensions(kpi_id: str) -> list[str]:
    contract = load_contract(kpi_id)
    return contract.get("dimensions", [])
