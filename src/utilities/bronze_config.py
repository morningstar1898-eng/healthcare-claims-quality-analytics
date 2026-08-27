"""Portable configuration model for Databricks Bronze notebooks."""

from dataclasses import dataclass
import uuid


@dataclass(frozen=True)
class BronzeConfig:
    source_base_path: str
    reference_base_path: str
    catalog: str
    bronze_schema: str
    ingestion_run_id: str


DEFAULTS = {
    "source_base_path": "/Volumes/main/healthcare_claims/source_files/raw",
    "reference_base_path": "/Volumes/main/healthcare_claims/source_files/reference",
    "catalog": "main",
    "bronze_schema": "healthcare_claims_bronze",
}


def configure_widgets(dbutils) -> BronzeConfig:
    """Create/read Databricks widgets shared by every source notebook."""
    for name, default in DEFAULTS.items():
        dbutils.widgets.text(name, default)
    dbutils.widgets.text("ingestion_run_id", str(uuid.uuid4()))
    return BronzeConfig(
        source_base_path=dbutils.widgets.get("source_base_path").rstrip("/"),
        reference_base_path=dbutils.widgets.get("reference_base_path").rstrip("/"),
        catalog=dbutils.widgets.get("catalog"),
        bronze_schema=dbutils.widgets.get("bronze_schema"),
        ingestion_run_id=dbutils.widgets.get("ingestion_run_id"),
    )
