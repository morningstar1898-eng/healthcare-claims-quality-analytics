"""Pure utility and Bronze scope-boundary tests."""

from pathlib import Path
import pytest

from src.utilities.bronze_ingestion import qualified_table, source_file_path

ROOT = Path(__file__).resolve().parents[1]


def test_portable_source_paths_and_qualified_names():
    assert source_file_path("/Volumes/main/healthcare/source/raw/", "claims") == "/Volumes/main/healthcare/source/raw/claims.csv"
    assert qualified_table("main", "healthcare_claims_bronze", "claims") == "`main`.`healthcare_claims_bronze`.`bronze_claims`"


def test_windows_and_unsupported_paths_fail_clearly():
    with pytest.raises(ValueError, match="Windows path"):
        source_file_path("C:\\Users\\example\\data", "claims")
    with pytest.raises(ValueError, match="Unsupported Bronze dataset"):
        source_file_path("/Volumes/main/source/raw", "not_a_feed")


def test_ingestion_utility_contains_no_business_cleansing_operations():
    source = (ROOT / "src" / "utilities" / "bronze_ingestion.py").read_text(encoding="utf-8")
    forbidden = ("dropDuplicates(", ".fillna(", ".dropna(", "paid_amount <", "provider_id ==")
    assert not any(term in source for term in forbidden)
    assert '.mode("overwrite")' in source
    assert '.format("delta")' in source
