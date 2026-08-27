"""Shared readers for generated Phase 2 artifacts."""

from pathlib import Path
import json
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope="session")
def generated():
    raw = ROOT / "data" / "raw"
    datasets = {name: pd.read_csv(raw / f"{name}.csv") for name in ["claims", "members", "providers", "coders", "business_units", "coding_audits", "claim_status_history", "quality_rules"]}
    datasets["manifest"] = pd.read_csv(ROOT / "data" / "reference" / "injected_quality_defects.csv")
    return datasets

@pytest.fixture(scope="session")
def summary():
    return json.loads((ROOT / "data" / "reference" / "generation_summary.json").read_text(encoding="utf-8"))
