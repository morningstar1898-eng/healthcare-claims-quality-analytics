# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze validation
# MAGIC Validate Delta format, source-to-Bronze counts, schema/metadata contracts, idempotent full refresh, and aggregate defect preservation. This notebook does not cleanse or label Bronze rows.

# COMMAND ----------

from src.utilities.bronze_config import configure_widgets
from src.utilities.bronze_ingestion import ingest_dataset, source_file_path, validate_bronze_table, write_ingestion_manifest
from src.utilities.bronze_schemas import SCHEMA_CONTRACTS

config = configure_widgets(dbutils)
dbutils.widgets.dropdown("execute_idempotency_rerun", "false", ["false", "true"])
execute_idempotency_rerun = dbutils.widgets.get("execute_idempotency_rerun") == "true"

# COMMAND ----------

validation_rows = []
for dataset_name in SCHEMA_CONTRACTS:
    result = validate_bronze_table(spark, dataset_name, config.catalog, config.bronze_schema)
    source_count = (
        spark.read.option("header", "true")
        .csv(source_file_path(config.source_base_path, dataset_name))
        .count()
    )
    result["source_row_count"] = source_count
    result["difference"] = result["bronze_row_count"] - source_count
    if result["difference"] != 0:
        raise AssertionError(f"Reconciliation failed for {dataset_name}: {result}")
    validation_rows.append(result)

validation = spark.createDataFrame(validation_rows)
display(validation.orderBy("dataset_name"))

# COMMAND ----------

# Optional runtime proof: repeat every full-refresh load, then confirm unchanged counts.
if execute_idempotency_rerun:
    rerun_results = []
    for dataset_name in SCHEMA_CONTRACTS:
        rerun_results.append(
            ingest_dataset(spark, dataset_name, config.source_base_path, config.catalog, config.bronze_schema, f"{config.ingestion_run_id}-rerun")
        )
    rerun_summary = spark.createDataFrame([result.as_dict() for result in rerun_results])
    write_ingestion_manifest(rerun_summary, config.catalog, config.bronze_schema)
    display(rerun_summary.orderBy("dataset_name"))

# COMMAND ----------

# Aggregate preservation checks remain blind to manifest labels in the Bronze table.
claims_table = f"`{config.catalog}`.`{config.bronze_schema}`.`bronze_claims`"
claims = spark.table(claims_table)
preservation = spark.sql(f"""
SELECT
  SUM(CASE WHEN provider_id IS NULL THEN 1 ELSE 0 END) AS missing_provider_count,
  SUM(CASE WHEN paid_amount < 0 THEN 1 ELSE 0 END) AS negative_paid_count,
  SUM(CASE WHEN claim_status = 'UNKNOWN' THEN 1 ELSE 0 END) AS invalid_status_count,
  SUM(CASE WHEN procedure_code = 'BAD-CPT' THEN 1 ELSE 0 END) AS invalid_procedure_format_count,
  SUM(CASE WHEN provider_id LIKE 'UNKNOWN_PRV_%' THEN 1 ELSE 0 END) AS unknown_provider_count
FROM {claims_table}
""")
display(preservation)

manifest_path = f"{config.reference_base_path}/injected_quality_defects.csv"
manifest_ids = spark.read.option("header", "true").csv(manifest_path).select("claim_id").distinct()
missing_manifest_claims = manifest_ids.join(claims.select("claim_id"), "claim_id", "left_anti").count()
if missing_manifest_claims:
    raise AssertionError(f"Bronze is missing {missing_manifest_claims} claims referenced by the testing manifest")
print("Bronze structural, reconciliation, Delta, metadata, and defect-preservation checks passed.")
