# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze setup
# MAGIC Configure project-owned catalog/schema inputs, verify the source location, and create only the Bronze schema.

# COMMAND ----------

from src.utilities.bronze_config import configure_widgets

config = configure_widgets(dbutils)

if "\\" in config.source_base_path:
    raise ValueError("Use a Databricks-accessible path such as a Unity Catalog Volume, not a Windows path.")

spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{config.catalog}`.`{config.bronze_schema}`")

required_files = [
    "claims.csv", "members.csv", "providers.csv", "coders.csv",
    "business_units.csv", "coding_audits.csv", "claim_status_history.csv", "quality_rules.csv",
]
available_names = {item.name for item in dbutils.fs.ls(config.source_base_path)}
missing_files = sorted(set(required_files) - available_names)
if missing_files:
    raise FileNotFoundError(f"Missing required Bronze source files: {missing_files}")

print(f"Bronze target: {config.catalog}.{config.bronze_schema}")
print(f"Source base path: {config.source_base_path}")
print(f"Ingestion run ID: {config.ingestion_run_id}")

# COMMAND ----------

display(spark.createDataFrame([(name, f"{config.source_base_path}/{name}") for name in required_files], ["source_file", "source_path"]))
