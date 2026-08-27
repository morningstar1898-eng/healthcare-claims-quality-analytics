"""Reusable Spark-native Bronze ingestion and validation utilities."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Iterable

from .bronze_schemas import BRONZE_TABLES, TECHNICAL_COLUMNS, build_spark_schema, business_columns


@dataclass(frozen=True)
class IngestionResult:
    dataset_name: str
    source_path: str
    source_row_count: int
    bronze_row_count: int
    ingestion_run_id: str
    ingested_at: str
    status: str
    corrupt_record_count: int

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def qualified_table(catalog: str, schema: str, dataset_name: str) -> str:
    """Return a controlled three-part table identifier."""
    for value, label in ((catalog, "catalog"), (schema, "schema")):
        if not value.replace("_", "").isalnum():
            raise ValueError(f"Invalid {label} identifier: {value!r}")
    try:
        table = BRONZE_TABLES[dataset_name]
    except KeyError as exc:
        raise ValueError(f"Unsupported Bronze dataset: {dataset_name}") from exc
    return f"`{catalog}`.`{schema}`.`{table}`"


def source_file_path(source_base_path: str, dataset_name: str) -> str:
    """Construct a portable Spark path for one source CSV."""
    if dataset_name not in BRONZE_TABLES:
        raise ValueError(f"Unsupported Bronze dataset: {dataset_name}")
    if not source_base_path or "\\" in source_base_path:
        raise ValueError("source_base_path must be a non-empty Databricks-accessible path, not a Windows path")
    return f"{source_base_path.rstrip('/')}/{dataset_name}.csv"


def read_source_csv(spark, source_path: str, dataset_name: str):
    """Read a CSV using a strict schema while retaining malformed raw rows."""
    from pyspark.sql import functions as F

    return (
        spark.read.format("csv")
        .option("header", "true")
        .option("mode", "PERMISSIVE")
        .option("columnNameOfCorruptRecord", "_corrupt_record")
        .option("dateFormat", "yyyy-MM-dd")
        .option("timestampFormat", "yyyy-MM-dd['T'HH:mm:ss]")
        .schema(build_spark_schema(dataset_name, include_corrupt_record=True))
        .load(source_path)
        .withColumn("_source_file", F.input_file_name())
    )


def ingest_dataset(spark, dataset_name: str, source_base_path: str, catalog: str, bronze_schema: str, run_id: str) -> IngestionResult:
    """Full-refresh one source into Delta without business cleansing."""
    from pyspark.sql import functions as F

    path = source_file_path(source_base_path, dataset_name)
    header_columns = tuple(
        spark.read.format("csv").option("header", "true").option("inferSchema", "false").load(path).columns
    )
    if header_columns != business_columns(dataset_name):
        raise ValueError(
            f"Source header mismatch for {dataset_name}: expected={business_columns(dataset_name)}, actual={header_columns}"
        )
    frame = read_source_csv(spark, path, dataset_name).cache()
    actual_business_columns = tuple(column for column in frame.columns if column not in {"_corrupt_record", "_source_file"})
    if actual_business_columns != business_columns(dataset_name):
        raise ValueError(f"Source contract mismatch for {dataset_name}: {actual_business_columns}")
    source_count = frame.count()
    corrupt_count = frame.filter(F.col("_corrupt_record").isNotNull()).count()
    ingested_at = datetime.now(timezone.utc).isoformat()
    bronze = (
        frame.withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_ingestion_run_id", F.lit(run_id))
    )
    table_name = qualified_table(catalog, bronze_schema, dataset_name)
    (
        bronze.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(table_name)
    )
    bronze_count = spark.table(table_name).count()
    frame.unpersist()
    status = "SUCCEEDED" if source_count == bronze_count else "FAILED_RECONCILIATION"
    result = IngestionResult(dataset_name, path, source_count, bronze_count, run_id, ingested_at, status, corrupt_count)
    if status != "SUCCEEDED":
        raise RuntimeError(f"Row reconciliation failed for {dataset_name}: source={source_count}, bronze={bronze_count}")
    return result


def ingest_datasets(spark, dataset_names: Iterable[str], source_base_path: str, catalog: str, bronze_schema: str, run_id: str):
    """Ingest several datasets and return a Spark reconciliation DataFrame."""
    results = [ingest_dataset(spark, name, source_base_path, catalog, bronze_schema, run_id) for name in dataset_names]
    return spark.createDataFrame([result.as_dict() for result in results])


def write_ingestion_manifest(summary_frame, catalog: str, bronze_schema: str) -> str:
    """Upsert current dataset reconciliation results into a compact Delta manifest."""
    from delta.tables import DeltaTable

    plain_name = f"{catalog}.{bronze_schema}.bronze_ingestion_manifest"
    quoted_name = f"`{catalog}`.`{bronze_schema}`.`bronze_ingestion_manifest`"
    if summary_frame.sparkSession.catalog.tableExists(plain_name):
        (
            DeltaTable.forName(summary_frame.sparkSession, plain_name).alias("target")
            .merge(summary_frame.alias("source"), "target.dataset_name = source.dataset_name")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute()
        )
    else:
        summary_frame.write.format("delta").mode("overwrite").saveAsTable(quoted_name)
    return quoted_name


def validate_bronze_table(spark, dataset_name: str, catalog: str, bronze_schema: str) -> dict[str, object]:
    """Validate schema, metadata, and Delta storage for an existing table."""
    table_name = qualified_table(catalog, bronze_schema, dataset_name)
    frame = spark.table(table_name)
    missing_columns = set(business_columns(dataset_name) + TECHNICAL_COLUMNS) - set(frame.columns)
    if missing_columns:
        raise AssertionError(f"{table_name} is missing columns: {sorted(missing_columns)}")
    detail = spark.sql(f"DESCRIBE DETAIL {table_name}").first().asDict()
    if detail["format"].lower() != "delta":
        raise AssertionError(f"{table_name} is not Delta")
    return {"dataset_name": dataset_name, "table_name": table_name, "bronze_row_count": frame.count(), "format": detail["format"], "metadata_columns_present": True}
