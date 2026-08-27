# System Architecture

## Overview

The planned system uses an ELT-oriented lakehouse architecture. Synthetic source records are extracted and loaded to Bronze without business transformation. Databricks then performs distributed validation and transformation to produce conformed Silver records and dimensional Gold data.

```text
Extract synthetic sources
          |
          v
Load raw data to Bronze
          |
          v
Transform in Databricks
          |
          v
       Silver
          |
          v
        Gold
```

This approach retains original source values, supports traceable transformations and reprocessing, and lets multiple downstream models reuse conformed data. Some boundary validation or preprocessing may technically resemble ETL. Real systems commonly mix ETL and ELT; the distinction does not override a sound control or performance requirement.

## Components and responsibilities

| Component | Responsibility |
|---|---|
| Synthetic source files | Reproducible, non-PHI claims and reference inputs |
| Bronze Delta | Immutable-as-practical raw preservation plus ingestion metadata |
| Silver Delta | Type standardization, cleansing, conformance, validation, and exception separation |
| Gold Delta | Stable business metrics, dimensional facts and dimensions, and report-ready history |
| Databricks compute | Scalable SQL/PySpark transformation and quality execution |
| Power BI | Governed semantic measures and interactive analytical reporting |
| Dataverse | Current operational issue assignment, status, notes, and resolution state |
| Power Apps | Reviewer-facing issue investigation and resolution experience |

Quality exceptions originate from governed validation results. Eligible exceptions may create or update workflow records through a controlled, idempotent integration. Resolution state can later be copied back to the analytical platform for historical reporting without making Dataverse the source of claim facts.

## Analytical and operational storage boundary

Databricks and Delta Lake form the analytical platform: they retain high-volume claim history, transformation lineage, rule results, and datasets designed for aggregation. Dataverse supports transactional application behavior: record ownership, assignment, mutable status, notes, and user interactions.

The Power Apps issue table must not become the primary analytical warehouse. Dataverse is optimized for application state rather than large-scale claim transformations, reproducible historical calculations, or lakehouse lineage. Using it as the warehouse would duplicate claim data, couple analytics to application changes, raise cost and capacity concerns, and make metric reconciliation harder. Conversely, using a report dataset as the workflow database would provide weak concurrency, transaction, and record-ownership behavior. The integration therefore passes only the context needed for issue handling and retains stable cross-system identifiers.

## Gold dimensional modeling strategy

The tentative star-schema-style model is:

```text
                    DimMember
                        |
DimProvider ---- FactClaims ---- DimDate
     |                  |
DimBusinessUnit     DimProcedure
                        |
                    DimDiagnosis
```

Additional planned facts are `FactClaimQuality`, `FactDataQualityIssue`, and `FactOperationalMetric`.

- **FactClaims grain:** one row per claim.
- **FactClaimQuality grain:** one row per claim audit or quality evaluation.
- **FactDataQualityIssue grain:** one row per rule failure.
- **Dimensions:** reusable descriptive context for member demographics, provider, business unit, dates, procedure, and diagnosis.
- **Facts:** additive or carefully documented semi-additive measures and foreign keys at an explicit business event grain.
- **Keys:** source business keys preserve traceability; warehouse surrogate keys isolate analytics from source-key changes and support dimensional history where needed.
- **Referential integrity:** every fact foreign key will resolve to a dimension row, including governed unknown members when source references are absent.

Grain must be approved before physical DDL is implemented. This prevents double counting and ambiguous joins. The star design is planned because it gives Power BI understandable relationships, reusable dimensions, and predictable measure behavior; normalized operational models were considered but would make business analysis and semantic modeling less direct.

## Technology choices

Databricks and Delta Lake provide scalable processing, ACID table behavior, schema controls, and a shared SQL/PySpark environment. SQL expresses relational transformations and business metrics clearly; Python/PySpark supports reusable validation and data-generation logic. Power BI serves analytics, while Power Apps and Dataverse serve operational workflow. GitHub is the planned collaboration and version-control destination, but no remote is configured by Phase 1.

## Enterprise considerations

The demonstration targets a personal environment and approximately 75,000 synthetic claims. An enterprise implementation would add Unity Catalog access controls and lineage, managed identity and secrets, environment isolation, orchestration, CI/CD, monitoring and alerting, schema-evolution contracts, partition and optimization policies based on measured workload, cost controls, retention, recovery objectives, and production SLAs. These features remain design considerations until separately scoped.
