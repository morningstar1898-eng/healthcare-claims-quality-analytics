# Testing Strategy

Phase 2 includes executable tests for deterministic generation, source contracts, relationships, controlled defects, and business tendencies. The full generated raw files remain local and ignored, while tests read the current generation output produced by the documented command.

## Planned coverage

- **Data generation:** expected schema and row count, deterministic seeds, referential consistency, and controlled error injection.
- **Bronze:** ingestion reconciliation, schema capture, load metadata, replay behavior, and raw-value preservation.
- **Silver:** cleansing, standardization, deduplication, conformance, and rule application.
- **Data quality:** known failures trigger expected rules; known valid records do not create false failures; rule metadata and severity are retained.
- **Gold:** fact-grain uniqueness, dimension relationships, unknown-member handling, and correct aggregations.
- **Analytics:** controlled cases produce expected KPI, trend, denial, processing-time, and financial results.

Future test suites should include focused unit tests, data-contract checks, layer reconciliations, and a small number of end-to-end scenarios. Tests must validate actual behavior and be runnable in the environment appropriate to the component. No empty or unconditional tests should be added merely to report a passing suite.
