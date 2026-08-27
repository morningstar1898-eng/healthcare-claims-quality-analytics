# Databricks notebook source
# MAGIC %md
# MAGIC # Ingest Bronze reference entities
# MAGIC Full-refresh members, providers, coders, business units, and quality-rule metadata with strict schemas.

# COMMAND ----------

from src.utilities.bronze_config import configure_widgets
from src.utilities.bronze_ingestion import ingest_datasets, write_ingestion_manifest

config = configure_widgets(dbutils)
datasets = ["members", "providers", "coders", "business_units", "quality_rules"]
summary = ingest_datasets(spark, datasets, config.source_base_path, config.catalog, config.bronze_schema, config.ingestion_run_id)
write_ingestion_manifest(summary, config.catalog, config.bronze_schema)
display(summary.orderBy("dataset_name"))
