# Architecture Decision Log

## ADR 001 — Databricks Lakehouse

### Context
The platform needs traceable ingestion, distributed transformations, Delta storage, SQL analytics, and a path from demonstration volume to larger workloads.

### Decision
Use Databricks and Delta Lake for the analytical data engineering and storage layers.

### Rationale
Databricks provides a shared SQL/PySpark execution environment, while Delta supports transactional tables and governed layer boundaries. It aligns the portfolio with the target role without adding an unrelated cloud stack.

### Alternatives Considered
A local-only Python/database stack would be simpler and cheaper but would demonstrate less of the target operating model. A second cloud warehouse was rejected because it adds integration work without a current business requirement.

### Tradeoffs
Databricks introduces workspace configuration, platform cost, and deployment concerns. The demonstration must remain reproducible without implying enterprise scale has been tested.

## ADR 002 — Medallion Architecture

### Context
Raw preservation, reusable cleansing, and stable analytical models have different change and control needs.

### Decision
Separate Bronze raw data, Silver validated/conformed data, and Gold business-ready data. Do not bypass layers for convenience.

### Rationale
The layers make transformations traceable, allow reprocessing, isolate source changes, and prevent report-specific logic from contaminating raw ingestion.

### Alternatives Considered
A single transformed table would reduce initial files but obscure lineage and mix responsibilities. More numerous domain layers were considered premature for this scope.

### Tradeoffs
Layering adds storage, orchestration, reconciliation, and naming discipline. Each materialization must have a defined purpose to avoid needless duplication.

## ADR 003 — Dimensional Gold Model

### Context
Power BI needs understandable relationships and consistent aggregations across claims, providers, units, dates, procedures, diagnoses, and quality events.

### Decision
Use a star-schema-style Gold model with explicitly declared fact grains and conformed dimensions.

### Rationale
Dimensional models make business measures and filter paths easier to understand, reduce ambiguous joins, and support reusable semantic models.

### Alternatives Considered
A normalized operational model preserves transaction structure but complicates common analytical queries. A single wide table is convenient initially but duplicates attributes and becomes difficult to govern.

### Tradeoffs
Surrogate-key management and dimensional history add engineering work. The grain of every fact must be finalized before physical implementation to prevent double counting.

## ADR 004 — Dataverse for Workflow State

### Context
Quality reviewers need assignment, status transitions, notes, timestamps, and record ownership, while claim analytics require scalable historical processing.

### Decision
Store operational workflow state in Dataverse and keep analytical facts and quality results in Delta. Exchange only necessary context through a controlled integration.

### Rationale
Dataverse supports Power Apps transactions, security, and mutable application records. Delta supports high-volume history, transformation lineage, and repeatable analytics.

### Alternatives Considered
Managing workflow only in report datasets lacks transactional update behavior. Storing the analytical warehouse in Dataverse creates scale, cost, lineage, and coupling concerns.

### Tradeoffs
Two stores require identifiers, synchronization, idempotency, monitoring, and a clear system-of-record policy. Resolution data may be temporarily stale in analytics.

## ADR 005 — Synthetic Healthcare Data

### Context
The project must demonstrate realistic claims concepts without exposing patients or requiring production-system access.

### Decision
Use only seeded synthetic data and exclude direct identifiers such as names, street addresses, phone numbers, and Social Security numbers.

### Rationale
Synthetic data protects privacy, improves reproducibility, permits controlled error injection, and makes the portfolio shareable.

### Alternatives Considered
Public de-identified datasets may have restrictive schemas or residual re-identification considerations. Real data is outside scope and prohibited.

### Tradeoffs
Synthetic distributions may not reproduce real operational complexity. Documentation and demonstrations must not present synthetic findings as real healthcare evidence.

## ADR 006 — Python + SQL

### Context
The platform needs both relational analytics and modular generation, validation, and orchestration logic.

### Decision
Use SQL for readable set-based transformations and analytical questions, and Python/PySpark for reusable programmatic processing.

### Rationale
Each language is used where it communicates intent well. The combination also reflects common Databricks team workflows and the target role.

### Alternatives Considered
SQL-only implementation makes complex generation and reusable validation awkward. Python-only implementation can hide relational business logic from analysts and duplicate database capabilities.

### Tradeoffs
Multiple languages require shared conventions and metric ownership to avoid divergent implementations. Business logic should have one governed definition even when exposed through both languages.

## ADR 007 — Strict, Idempotent Bronze Ingestion

### Context
Phase 3 must preserve imperfect CSV source values while producing predictable Delta interfaces that can be reconciled and rerun safely.

### Decision
Use explicit PySpark schemas, `DecimalType(12,2)` for financial values, consistent ingestion metadata, permissive physical parsing with `_corrupt_record`, and project-table full-refresh overwrite. Validate actual CSV headers before typed reads and upsert one reconciliation row per dataset into a Delta manifest.

### Rationale
Explicit contracts prevent inference drift; decimals preserve cent-level values; lineage metadata supports debugging; raw malformed text prevents silent loss; overwrite makes the demonstration idempotent. Full refresh is proportionate to the reproducible 75,000-claim portfolio dataset.

### Alternatives Considered
Schema inference was rejected as unpredictable. Append-only loading without checkpoints would duplicate data on rerun. Auto Loader and MERGE are appropriate production candidates but add orchestration and state that this phase does not require.

### Tradeoffs
Strict headers deliberately stop unexpected changes and require contract review. Full refresh rewrites data and does not retain batch history. `_corrupt_record` preserves technically malformed input but downstream logic must decide its disposition. Production ingestion would need incremental state, monitoring, retention, and controlled schema evolution.
