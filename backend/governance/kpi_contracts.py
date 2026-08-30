"""Load and validate KPI semantic contracts from YAML files."""
import os
import yaml
from pathlib import Path

CONTRACTS_DIR = Path(__file__).parent.parent.parent / "contracts"


def load_contract(kpi_id: str) -> dict:
    path = CONTRACTS_DIR / f"{kpi_id}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Contract not found: {path}")
    with open(path, "r") as f:
        return yaml.safe_load(f)


def get_all_contracts() -> list[dict]:
    contracts = []
    for f in sorted(CONTRACTS_DIR.glob("*.yaml")):
        with open(f, "r") as fh:
            contracts.append(yaml.safe_load(fh))
    return contracts


def validate_contract(contract: dict) -> bool:
    required = ["kpi_id", "display_name", "formula", "thresholds", "freshness", "access", "owner"]
    return all(k in contract for k in required)
