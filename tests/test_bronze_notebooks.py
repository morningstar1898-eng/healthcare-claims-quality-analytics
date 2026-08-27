"""Syntax and coverage checks for source-controlled Databricks notebooks."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_ROOT = ROOT / "databricks" / "01_bronze"


def test_expected_notebooks_exist_and_compile():
    expected = [
        "00_bronze_setup.py", "01_ingest_reference_entities.py", "02_ingest_claims.py",
        "03_ingest_coding_audits.py", "04_ingest_claim_status_history.py", "05_bronze_validation.py",
    ]
    for name in expected:
        path = NOTEBOOK_ROOT / name
        source = path.read_text(encoding="utf-8")
        assert source.startswith("# Databricks notebook source")
        compile(source, str(path), "exec")


def test_validation_notebook_covers_delta_reconciliation_rerun_and_manifest():
    source = (NOTEBOOK_ROOT / "05_bronze_validation.py").read_text(encoding="utf-8")
    for required in ("validate_bronze_table", "difference", "execute_idempotency_rerun", "injected_quality_defects.csv", "missing_manifest_claims"):
        assert required in source
