# Databricks Bronze Execution Guide

This guide executes the implemented Phase 3 pipeline in an authorized Databricks workspace. Local/static validation has passed, but the repository has not been connected to a workspace by Codex. Complete every runtime check below before treating Bronze as validated.

## 1. Confirm and regenerate local sources

The complete CSV files are in `data/raw/` relative to the repository root. Because full raw files are intentionally ignored by Git, regenerate them before upload if they are absent:

```powershell
.\.venv\Scripts\python.exe -m src.generation.generate_all
```

Upload these eight source feeds:

```text
claims.csv
members.csv
providers.csv
coders.csv
business_units.csv
coding_audits.csv
claim_status_history.csv
quality_rules.csv
```

Also upload `data/reference/injected_quality_defects.csv` to a separate reference path. It is testing ground truth, not a source feed.

## 2. Create a Unity Catalog Volume

Run the following in a Databricks SQL editor with a catalog you are authorized to use. Change `main` if required:

```sql
CREATE SCHEMA IF NOT EXISTS main.healthcare_claims;
CREATE VOLUME IF NOT EXISTS main.healthcare_claims.source_files;
```

Recommended locations:

```text
/Volumes/main/healthcare_claims/source_files/raw/
/Volumes/main/healthcare_claims/source_files/reference/
```

If Unity Catalog Volumes are unavailable, use another workspace-accessible DBFS or cloud-storage path and supply it through notebook widgets. Never use the local Windows path in Spark code.

## 3. Upload files

In Catalog Explorer:

1. Open **Catalogs > main > healthcare_claims > Volumes > source_files**.
2. Create or open a `raw` directory.
3. Upload the eight source CSVs to `raw` without renaming them.
4. Create or open a `reference` directory.
5. Upload only `injected_quality_defects.csv` to `reference`.
6. Confirm `claims.csv` and `claim_status_history.csv` completed; they are the largest files.

Alternatively, copy the files with an approved CLI or cloud-storage process. The final paths, not the upload tool, are the notebook contract.

## 4. Make the repository available

Use a Databricks Git folder connected to this repository, or import the source-controlled files while preserving repository structure. Attach a current Databricks Runtime cluster with Delta Lake and Unity Catalog access. The notebooks import `src.utilities`, so run them from the repository context rather than copying isolated notebook bodies.

## 5. Configure widgets

Each notebook exposes the same parameters:

| Widget | Demonstration default | Change when |
|---|---|---|
| `source_base_path` | `/Volumes/main/healthcare_claims/source_files/raw` | Files use another volume/storage path |
| `reference_base_path` | `/Volumes/main/healthcare_claims/source_files/reference` | Manifest uses another path |
| `catalog` | `main` | Your writable catalog differs |
| `bronze_schema` | `healthcare_claims_bronze` | You need an environment-specific schema |
| `ingestion_run_id` | generated UUID | A job/orchestrator supplies its own batch ID |

Use one run ID across notebooks for a coordinated run. Job parameters may override the defaults.

## 6. Run notebooks in order

1. `databricks/01_bronze/00_bronze_setup.py`
2. `databricks/01_bronze/01_ingest_reference_entities.py`
3. `databricks/01_bronze/02_ingest_claims.py`
4. `databricks/01_bronze/03_ingest_coding_audits.py`
5. `databricks/01_bronze/04_ingest_claim_status_history.py`
6. `databricks/01_bronze/05_bronze_validation.py`

For the final validation notebook, set `execute_idempotency_rerun=true` once. It repeats each full refresh with a new run suffix and proves row counts do not double.

## 7. Expected objects and counts

The default target is `main.healthcare_claims_bronze`.

| Table | Expected rows from the current Phase 2 run |
|---|---:|
| `bronze_claims` | 75,000 |
| `bronze_members` | 12,000 |
| `bronze_providers` | 750 |
| `bronze_coders` | 60 |
| `bronze_business_units` | 5 |
| `bronze_coding_audits` | 11,000 |
| `bronze_claim_status_history` | 311,047 |
| `bronze_quality_rules` | 15 |
| `bronze_ingestion_manifest` | 8 |

Use actual CSV counts if Phase 2 is deliberately regenerated with another configuration.

Every source table must also contain `_ingested_at`, `_source_file`, `_ingestion_run_id`, and `_corrupt_record`. `_corrupt_record` retains the original text of a physically malformed row; the current Phase 2 sources are expected to parse without corrupt records.

## 8. Validate in Databricks

Run `sql/quality/phase3_bronze_validation.sql` after the validation notebook. For every source table confirm:

1. source count equals Bronze count;
2. `DESCRIBE DETAIL` reports `delta`;
3. all expected business and metadata columns exist;
4. the ingestion manifest status is `SUCCEEDED` and difference is zero;
5. rerunning with `execute_idempotency_rerun=true` leaves the same business row counts;
6. aggregate preservation output shows known source imperfections remain present;
7. zero claim IDs from the testing manifest are absent from Bronze.

Capture the notebook reconciliation output and Delta table details as Phase 3 runtime evidence.

## 9. Common errors

- **Path not found:** verify the Volume directory and filenames; the base path must end at `raw`, not at a CSV.
- **Permission denied:** request `USE CATALOG`, `USE SCHEMA`, `READ VOLUME`, `CREATE SCHEMA`, and table-creation permissions appropriate to your environment.
- **Catalog/schema not found:** update all widgets to the catalog and schema you created.
- **`src` import fails:** run from a Databricks Git folder containing the complete repository, or add the repository root to the cluster Python path.
- **Header mismatch:** do not reorder or rename CSV columns. Regenerate Phase 2 or deliberately update the contract after review.
- **Decimal/date parse issue:** inspect `_corrupt_record`; do not cleanse the source in Bronze.
- **Count doubles after rerun:** confirm code uses `mode("overwrite")`; do not change the demonstration load to append.
- **Manifest file missing:** upload it to the reference path. It is required only for the final preservation check, not source-table ingestion.

## Production differences

The demonstration uses explicit contracts and a reproducible full refresh. A production design would normally add Auto Loader or another incremental mechanism, checkpoints and source watermarks, immutable batch history, controlled schema-evolution review, orchestration, alerts, data contracts, Unity Catalog lineage and least privilege, managed identity/secrets, retention policies, and measured partition/optimization choices. Unexpected healthcare-source schema changes should be reviewed rather than automatically accepted.
