# Healthcare Claims Quality & Operations Analytics Platform

This project is a planned end-to-end data product for analyzing healthcare claim operations, coding quality, and data-quality issues. It addresses fragmented reporting, slow manual investigation, and the absence of a consistent workflow for assigning and resolving identified issues.

## Architecture overview

Synthetic source records will be loaded unchanged into a Databricks Bronze layer, standardized and validated in Silver, and modeled for analytics in Gold. Power BI will consume the analytical model. Quality exceptions will support a separate operational workflow in Dataverse and Power Apps. This separation keeps analytical history in the lakehouse while Dataverse manages mutable application state.

## Planned technology stack

- Databricks and Delta Lake
- PySpark and Python
- SQL
- Power BI
- Power Apps and Dataverse
- Git and GitHub

## Planned business capabilities

- Claims volume, payment, denial, and turnaround analytics
- Coding-quality and recurring-error analysis
- Reusable data-quality validation and exception capture
- Dimensional modeling for governed reporting
- Operational issue assignment, investigation, and resolution
- Leadership KPIs and trend reporting

## Repository map

| Path | Purpose |
|---|---|
| `config/` | Version-safe configuration examples and conventions |
| `data/` | Local synthetic raw, reference, and sample data boundaries |
| `src/` | Reusable Python generation, validation, transformation, and utility modules |
| `sql/` | DDL, transformation, quality, and analytical SQL |
| `databricks/` | Layer-specific Databricks assets |
| `powerbi/` | Power BI design notes and, later, semantic-model artifacts |
| `powerapps/` | Power Apps and Dataverse workflow design notes |
| `docs/` | Architecture, requirements, decisions, process, and interview documentation |
| `tests/` | Executable test suites introduced with implemented behavior |
| `screenshots/` | Curated evidence for later demonstrations |

## Current build status

- **Phase 1: Complete** — repository structure, architecture, standards, requirements, and configuration foundation.
- **Phase 2: Complete** — deterministic synthetic source generation, controlled defects, representative samples, documentation, and behavioral tests.
- **Phase 3: Implementation complete; Databricks validation required** — source-controlled Bronze notebooks, strict schemas, Delta writes, metadata, reconciliation, and local/static tests are complete. The pipeline has not yet run in the target workspace.
- **Phase 4+: Not yet implemented** — no Silver transformations, Gold models, dashboards, or workflow application exists.

Generate the complete local dataset from the repository root:

```bash
python -m src.generation.generate_all
```

The command uses `config/project_config.example.yaml`. Full raw outputs remain ignored by Git because they are reproducible; representative samples and generation evidence are versioned.

To execute Bronze, upload the eight raw CSVs to a workspace-accessible location and follow `docs/process/databricks_bronze_setup.md`. The default notebook configuration targets a Unity Catalog Volume and `main.healthcare_claims_bronze`; both are widget-configurable. Phase 3 must not be marked runtime-complete until the Delta tables, counts, metadata, defect preservation, and rerun behavior are validated in Databricks.

See [PROJECT_SPEC.md](PROJECT_SPEC.md) for scope and [BUILD_PLAN.md](BUILD_PLAN.md) for the phased delivery plan.

## Demonstration and enterprise boundaries

The demonstration implementation is designed for a modest synthetic dataset in a personal environment. An enterprise implementation would additionally require formal access control, secrets management, Unity Catalog governance, orchestration, CI/CD, monitoring, lineage, schema-evolution policies, cost controls, and production service levels. These concerns are design considerations, not claims about the current implementation.

## Privacy statement

All project data will be synthetic. No protected health information (PHI), production healthcare records, credentials, or production connections are used.
