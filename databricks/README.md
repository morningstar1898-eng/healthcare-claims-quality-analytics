# Databricks Assets

This area contains source-format Databricks notebooks grouped by Medallion responsibility. Phase 3 implements `01_bronze/` using shared contracts and ingestion functions under `src/utilities/`. The remaining layer directories are intentionally empty.

Bronze uses configurable Unity Catalog paths, explicit PySpark schemas, Delta full-refresh tables, lineage metadata, reconciliation, and optional idempotency rerun validation. Follow `docs/process/databricks_bronze_setup.md`; runtime execution in the target workspace is still required.
