-- Databricks SQL ingestion-only validation. Replace catalog/schema if configured differently.
USE CATALOG main;
USE SCHEMA healthcare_claims_bronze;

SELECT 'bronze_claims' AS table_name, COUNT(*) AS row_count FROM bronze_claims
UNION ALL SELECT 'bronze_members', COUNT(*) FROM bronze_members
UNION ALL SELECT 'bronze_providers', COUNT(*) FROM bronze_providers
UNION ALL SELECT 'bronze_coders', COUNT(*) FROM bronze_coders
UNION ALL SELECT 'bronze_business_units', COUNT(*) FROM bronze_business_units
UNION ALL SELECT 'bronze_coding_audits', COUNT(*) FROM bronze_coding_audits
UNION ALL SELECT 'bronze_claim_status_history', COUNT(*) FROM bronze_claim_status_history
UNION ALL SELECT 'bronze_quality_rules', COUNT(*) FROM bronze_quality_rules;

DESCRIBE DETAIL bronze_claims;
DESCRIBE TABLE bronze_claims;

SELECT
    dataset_name,
    source_row_count,
    bronze_row_count,
    bronze_row_count - source_row_count AS difference,
    ingestion_run_id,
    ingested_at,
    status,
    corrupt_record_count
FROM bronze_ingestion_manifest
ORDER BY dataset_name;
