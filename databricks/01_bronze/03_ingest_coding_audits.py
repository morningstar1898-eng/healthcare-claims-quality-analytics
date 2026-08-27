# Databricks notebook source
# MAGIC %md
# MAGIC # Ingest Bronze coding audits
# MAGIC Preserve submitted/expected codes, audit outcomes, categories, severity, and decimal financial impact.

# COMMAND ----------

from src.utilities.bronze_config import configure_widgets
from src.utilities.bronze_ingestion import ingest_dataset, write_ingestion_manifest

config = configure_widgets(dbutils)
result = ingest_dataset(spark, "coding_audits", config.source_base_path, config.catalog, config.bronze_schema, config.ingestion_run_id)
summary = spark.createDataFrame([result.as_dict()])
write_ingestion_manifest(summary, config.catalog, config.bronze_schema)
display(summary)
