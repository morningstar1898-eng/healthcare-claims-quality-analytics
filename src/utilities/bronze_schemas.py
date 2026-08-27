"""Strict PySpark schema contracts for Phase 3 Bronze source feeds.

PySpark imports are intentionally lazy so contracts remain locally testable without
requiring a Java/Spark installation. ``build_spark_schema`` is executed in Databricks.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FieldContract:
    """A source field's physical Bronze contract."""

    name: str
    data_type: str
    nullable: bool = True


SCHEMA_CONTRACTS: dict[str, tuple[FieldContract, ...]] = {
    "claims": (
        FieldContract("claim_id", "string", False), FieldContract("member_id", "string", False),
        FieldContract("provider_id", "string"), FieldContract("business_unit_id", "string", False),
        FieldContract("coder_id", "string", False), FieldContract("service_date", "date", False),
        FieldContract("received_date", "date", False), FieldContract("processed_date", "date"),
        FieldContract("diagnosis_code", "string", False), FieldContract("procedure_code", "string"),
        FieldContract("place_of_service", "string", False), FieldContract("billed_amount", "decimal(12,2)", False),
        FieldContract("allowed_amount", "decimal(12,2)", False), FieldContract("paid_amount", "decimal(12,2)", False),
        FieldContract("claim_status", "string", False), FieldContract("denial_reason", "string"),
        FieldContract("source_system", "string", False), FieldContract("claim_type", "string", False),
        FieldContract("units", "integer", False), FieldContract("network_status", "string", False),
        FieldContract("manual_review_flag", "boolean", False), FieldContract("adjustment_flag", "boolean", False),
    ),
    "members": (
        FieldContract("member_id", "string", False), FieldContract("age_band", "string", False),
        FieldContract("gender", "string", False), FieldContract("state", "string", False),
        FieldContract("plan_type", "string", False), FieldContract("effective_date", "date", False),
        FieldContract("termination_date", "date"),
    ),
    "providers": (
        FieldContract("provider_id", "string", False), FieldContract("provider_type", "string", False),
        FieldContract("specialty", "string", False), FieldContract("state", "string", False),
        FieldContract("network_status", "string", False), FieldContract("provider_group", "string", False),
    ),
    "coders": (
        FieldContract("coder_id", "string", False), FieldContract("team", "string", False),
        FieldContract("experience_band", "string", False), FieldContract("active_flag", "boolean", False),
    ),
    "business_units": (
        FieldContract("business_unit_id", "string", False), FieldContract("business_unit_name", "string", False),
        FieldContract("region", "string", False), FieldContract("operation_type", "string", False),
    ),
    "coding_audits": (
        FieldContract("audit_id", "string", False), FieldContract("claim_id", "string", False),
        FieldContract("coder_id", "string", False), FieldContract("audit_date", "date", False),
        FieldContract("submitted_diagnosis", "string", False), FieldContract("expected_diagnosis", "string", False),
        FieldContract("submitted_procedure", "string", False), FieldContract("expected_procedure", "string", False),
        FieldContract("audit_result", "string", False), FieldContract("error_category", "string"),
        FieldContract("severity", "string"), FieldContract("financial_impact", "decimal(12,2)", False),
    ),
    "claim_status_history": (
        FieldContract("history_id", "string", False), FieldContract("claim_id", "string", False),
        FieldContract("status", "string", False), FieldContract("status_timestamp", "timestamp", False),
        FieldContract("sequence_number", "integer", False),
    ),
    "quality_rules": (
        FieldContract("rule_id", "string", False), FieldContract("rule_name", "string", False),
        FieldContract("rule_category", "string", False), FieldContract("description", "string", False),
        FieldContract("severity", "string", False), FieldContract("is_active", "boolean", False),
    ),
}

BRONZE_TABLES = {dataset: f"bronze_{dataset}" for dataset in SCHEMA_CONTRACTS}
TECHNICAL_COLUMNS = ("_ingested_at", "_source_file", "_ingestion_run_id", "_corrupt_record")


def business_columns(dataset_name: str) -> tuple[str, ...]:
    """Return the ordered expected CSV columns for a dataset."""
    try:
        return tuple(field.name for field in SCHEMA_CONTRACTS[dataset_name])
    except KeyError as exc:
        raise ValueError(f"Unsupported Bronze dataset: {dataset_name}") from exc


def build_spark_schema(dataset_name: str, include_corrupt_record: bool = True):
    """Build a Databricks PySpark ``StructType`` from the portable contract."""
    from pyspark.sql.types import (
        BooleanType, DateType, DecimalType, IntegerType, StringType,
        StructField, StructType, TimestampType,
    )

    type_map = {
        "string": StringType(), "date": DateType(), "timestamp": TimestampType(),
        "integer": IntegerType(), "boolean": BooleanType(), "decimal(12,2)": DecimalType(12, 2),
    }
    fields = [StructField(field.name, type_map[field.data_type], field.nullable) for field in SCHEMA_CONTRACTS[dataset_name]]
    if include_corrupt_record:
        fields.append(StructField("_corrupt_record", StringType(), True))
    return StructType(fields)
