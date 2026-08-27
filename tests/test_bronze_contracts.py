"""Local contract checks for Phase 3 without pretending to execute Spark."""

from pathlib import Path
import pandas as pd

from src.utilities.bronze_schemas import BRONZE_TABLES, SCHEMA_CONTRACTS, TECHNICAL_COLUMNS, business_columns

ROOT = Path(__file__).resolve().parents[1]


def test_every_bronze_contract_matches_actual_csv_header():
    for dataset_name in SCHEMA_CONTRACTS:
        actual = tuple(pd.read_csv(ROOT / "data" / "raw" / f"{dataset_name}.csv", nrows=0).columns)
        assert actual == business_columns(dataset_name)


def test_all_eight_sources_have_consistent_table_names():
    assert len(BRONZE_TABLES) == 8
    assert all(table_name == f"bronze_{dataset_name}" for dataset_name, table_name in BRONZE_TABLES.items())
    assert TECHNICAL_COLUMNS == ("_ingested_at", "_source_file", "_ingestion_run_id", "_corrupt_record")


def test_financial_date_and_timestamp_contracts_are_explicit():
    contracts = {dataset: {field.name: field.data_type for field in fields} for dataset, fields in SCHEMA_CONTRACTS.items()}
    assert contracts["claims"]["billed_amount"] == "decimal(12,2)"
    assert contracts["claims"]["allowed_amount"] == "decimal(12,2)"
    assert contracts["claims"]["paid_amount"] == "decimal(12,2)"
    assert contracts["coding_audits"]["financial_impact"] == "decimal(12,2)"
    assert contracts["claims"]["service_date"] == "date"
    assert contracts["claim_status_history"]["status_timestamp"] == "timestamp"
