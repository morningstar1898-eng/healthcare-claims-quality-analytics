# Phase 3 Bronze Talking Points

These answers describe the implemented design. Actual Databricks runtime execution remains pending until the notebooks are run in the target workspace.

## What is the Bronze layer?

“Bronze is the source-fidelity layer of the lakehouse. I read each CSV with an explicit PySpark schema, retain the source business values, attach file, timestamp, and run metadata, and write a full-refresh Delta table. That gives Silver a traceable, reconciled interface without hiding source defects.”

## Why preserve bad records?

Business-invalid values are evidence about source quality. Removing a negative payment, unknown provider, or duplicate-like submission during ingestion would break lineage and make downstream quality results impossible to reconcile. Bronze keeps parseable bad values. Physically malformed rows remain present with their raw CSV text in `_corrupt_record` rather than being silently dropped.

## Why explicit schemas?

Explicit contracts make types and column expectations predictable, especially for dates, booleans, identifiers, and money. They prevent inference from changing with sample composition. The pipeline separately validates the actual header so missing or reordered columns fail clearly.

## Why decimal financial types?

Claims amounts and audit impact use `DecimalType(12,2)`. Binary floating point can introduce representation artifacts in equality and aggregation. Twelve digits with two decimal places comfortably covers the generated values while retaining cent precision.

## Why Delta?

Delta provides transactional table writes, schema enforcement, reliable overwrite behavior, and table history compatible with Databricks. This phase uses those practical capabilities without claiming that advanced optimization, change data feed, or time-travel recovery has been production-tested.

## Why not cleanse in Bronze?

Layer ownership stays explicit: Bronze ingests and traces; Silver standardizes and evaluates reusable quality rules; Gold defines analytical meaning. Correcting providers or payments in Bronze would mix responsibilities and obscure what the source supplied.

## How is the load rerunnable?

Each project-owned table uses a deterministic full-refresh overwrite. Rerunning the same files replaces the table rather than appending another copy. The validation notebook can execute a second refresh and reconcile unchanged counts. A small Delta manifest is upserted by dataset for observability.

## How would this change in production?

At enterprise scale I would evaluate Auto Loader or another incremental pattern, durable checkpoints, watermarks, idempotent batch identifiers, orchestration and alerting, data contracts, controlled schema evolution, Unity Catalog permissions and lineage, managed secrets or identity, retention and recovery policies, and workload-based storage optimization. I would not enable permissive schema evolution without review for a healthcare feed.
