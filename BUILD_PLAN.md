# Build Plan

Phases 1 and 2 are complete. Phase 3 implementation and local/static validation are complete, but Databricks workspace execution is pending. Outputs in later phases describe planned deliverables, not current capabilities.

## Phase 1 — Repository + Architecture

- **Objective:** establish scope, standards, architecture, requirements, repository boundaries, and validation-ready configuration.
- **Inputs:** business brief, target technology direction, stakeholder questions, privacy constraints.
- **Major tasks:** create structure and project instructions; document architecture, flow, requirements, decisions, testing, and product boundaries; initialize Git; validate paths and configuration.
- **Expected outputs:** root documentation, folder structure, configuration example, subsystem READMEs, and clean Git foundation.
- **Validation criteria:** acceptance-criteria review; repository tree and Git status inspected; YAML parses; Python package markers compile; required documents and privacy statements exist.
- **Dependencies:** none beyond local Git and Python/YAML tooling for validation.
- **Risks:** premature implementation, ambiguous future business rules, and documentation drifting from later code.
- **Definition of done:** every Phase 1 acceptance criterion is met without creating datasets or later-phase functionality.

## Phase 2 — Synthetic Healthcare Data Generation (Complete)

- **Objective:** create reproducible, plausible, synthetic source entities with controlled quality defects.
- **Inputs:** approved logical schemas, value domains, volumes, seed, and defect scenarios.
- **Major tasks:** implement modular generators, enforce non-PHI design, create referentially coherent entities, inject documented errors.
- **Expected outputs:** generated source datasets, generation metadata, and tests.
- **Validation criteria:** schema and count checks, deterministic seed behavior, expected error distribution, no identifying fields.
- **Dependencies:** Phase 1 and stakeholder approval of assumptions.
- **Risks:** unrealistic distributions, accidental quasi-identifiers, or errors that are too artificial.
- **Definition of done:** met. Seeded datasets regenerate through one command; measured patterns, relationships, schemas, and all 2,774 manifested defects are covered by validation and tests. Full raw CSVs are reproducible and ignored; samples and evidence are versioned.

## Phase 3 — Databricks Bronze Layer (Implementation Complete; Runtime Validation Pending)

- **Objective:** ingest source files into Delta while preserving raw values.
- **Inputs:** Phase 2 datasets and source contracts.
- **Major tasks:** define explicit schemas, ingest incrementally, capture load metadata, handle rejects without mutation.
- **Expected outputs:** Bronze Delta tables, ingestion code, run metadata, and tests.
- **Validation criteria:** source-to-Bronze counts reconcile, schemas are captured, and raw values are unchanged.
- **Dependencies:** Phase 2 and a configured Databricks environment.
- **Risks:** schema drift, duplicate loads, and environment-specific paths.
- **Definition of done:** code/design criteria are met locally. Final runtime definition of done remains pending until all eight Delta tables run in Databricks, source/Bronze counts reconcile, metadata and Delta format are confirmed, defect-preservation checks pass, and a rerun leaves counts unchanged.

## Phase 4 — Silver Transformations

- **Objective:** standardize, cleanse, and conform Bronze records.
- **Inputs:** Bronze tables and approved standardization rules.
- **Major tasks:** normalize types and codes, deduplicate under explicit policy, conform keys, and separate clean records from exceptions.
- **Expected outputs:** Silver tables, transformation modules, lineage metadata, and tests.
- **Validation criteria:** transformation cases pass, reconciliations explain exclusions, and rules are reusable.
- **Dependencies:** Phase 3 and agreed data contracts.
- **Risks:** silent information loss and unclear survivorship rules.
- **Definition of done:** Silver data is conformed, traceable, and suitable for quality evaluation and modeling.

## Phase 5 — Data-Quality Framework

- **Objective:** execute governed rules and capture actionable failures.
- **Inputs:** Silver data, quality-rule catalog, severity and disposition policies.
- **Major tasks:** implement the six quality dimensions, persist results, summarize runs, and define issue eligibility.
- **Expected outputs:** reusable rule framework, exception records, scorecards, and tests.
- **Validation criteria:** known failures trigger expected rules and valid fixtures avoid false failures.
- **Dependencies:** Phase 4 and stakeholder-approved thresholds.
- **Risks:** excessive false positives, unstable rules, and unclear ownership.
- **Definition of done:** rule results are deterministic, explainable, traceable, and tested.

## Phase 6 — Gold Dimensional Model

- **Objective:** publish analytics-ready facts and conformed dimensions.
- **Inputs:** accepted Silver data, quality results, finalized metric and grain definitions.
- **Major tasks:** finalize grains, implement dimensions and surrogate keys, build facts, manage unknown members, validate relationships.
- **Expected outputs:** Gold Delta model, model documentation, and tests.
- **Validation criteria:** fact grains are unique, relationships reconcile, measures match known cases.
- **Dependencies:** Phases 4–5 and approved business definitions.
- **Risks:** grain ambiguity, double counting, and slowly changing dimension errors.
- **Definition of done:** a documented star schema supports required questions without ambiguous joins.

## Phase 7 — Advanced SQL Analytics

- **Objective:** answer prioritized operational and quality questions with maintainable SQL.
- **Inputs:** Gold model and stakeholder requirements.
- **Major tasks:** implement trend, variance, denial, turnaround, provider-pattern, and financial-impact analyses.
- **Expected outputs:** documented analytical queries and result-validation fixtures.
- **Validation criteria:** each query maps to a requirement and returns correct known-case results.
- **Dependencies:** Phase 6.
- **Risks:** metric duplication or queries bypassing governed Gold logic.
- **Definition of done:** priority questions have validated, readable, reusable queries.

## Phase 8 — Power BI Semantic Model and Dashboard

- **Objective:** deliver governed interactive reporting.
- **Inputs:** Gold model, KPI definitions, user stories, visual design boundary.
- **Major tasks:** model relationships, create DAX measures, implement four report pages, apply usability and accessibility checks.
- **Expected outputs:** semantic model, report, measure catalog, and validation evidence.
- **Validation criteria:** KPIs reconcile to source queries; filters behave consistently; priority user journeys pass review.
- **Dependencies:** Phases 6–7.
- **Risks:** hidden metric logic, poor performance, and visual overload.
- **Definition of done:** reviewed report pages answer the agreed questions with reconciled measures.

## Phase 9 — Dataverse + Power Apps

- **Objective:** provide structured issue investigation and resolution.
- **Inputs:** issue contract, workflow roles, statuses, and security design.
- **Major tasks:** configure Dataverse tables, build screens and forms, validate assignments, status transitions, notes, and auditability.
- **Expected outputs:** Claims Quality Review app and operational data model.
- **Validation criteria:** role-based scenarios complete successfully and invalid transitions are controlled.
- **Dependencies:** Phase 5 issue outputs and an authorized Power Platform environment.
- **Risks:** licensing, connector constraints, and unclear record ownership.
- **Definition of done:** reviewers can consistently find, assign, investigate, and resolve synthetic issues.

## Phase 10 — Workflow Integration / Automation

- **Objective:** move eligible analytical exceptions into workflow and return resolution state for analysis.
- **Inputs:** quality exceptions, Dataverse contract, idempotency rules.
- **Major tasks:** orchestrate issue creation and status synchronization, add retries, monitoring, and duplicate prevention.
- **Expected outputs:** automated integration, run logs, alerts, and tests.
- **Validation criteria:** replay is idempotent, failures are observable, and lineage connects rule failure to issue.
- **Dependencies:** Phases 5 and 9.
- **Risks:** duplicate issues, stale synchronization, and credential handling.
- **Definition of done:** end-to-end issue movement is secure, monitored, recoverable, and tested.

## Phase 11 — Testing and Validation

- **Objective:** execute cross-component functional, reconciliation, and regression validation.
- **Inputs:** implemented components and acceptance criteria from all phases.
- **Major tasks:** run suites, test edge cases, reconcile layers and metrics, document defects and evidence.
- **Expected outputs:** consolidated results, defect log, and release recommendation.
- **Validation criteria:** critical tests pass and residual limitations are documented.
- **Dependencies:** implemented Phases 2–10.
- **Risks:** weak test data and environment-dependent results.
- **Definition of done:** evidence supports all material behavior claims.

## Phase 12 — Technical Documentation

- **Objective:** align operating and design documentation with the implemented system.
- **Inputs:** final architecture, code, tests, and deployment configuration.
- **Major tasks:** update diagrams, lineage, runbooks, data dictionary, rule catalog, and troubleshooting guidance.
- **Expected outputs:** implementation-accurate technical documentation.
- **Validation criteria:** links and examples are verified; reviewers can trace requirements to components.
- **Dependencies:** Phases 2–11.
- **Risks:** stale or duplicated documentation.
- **Definition of done:** another practitioner can understand, run, and evaluate the system.

## Phase 13 — Interview Preparation Guide

- **Objective:** translate implemented work into evidence-based interview narratives.
- **Inputs:** validated implementation, decisions, tradeoffs, and limitations.
- **Major tasks:** prepare concise stories, technical deep dives, business outcomes, and likely questions.
- **Expected outputs:** interview guide tied to actual artifacts.
- **Validation criteria:** every claim is supported and no performance or ROI is fabricated.
- **Dependencies:** Phase 12.
- **Risks:** overstatement or excessive implementation detail without business context.
- **Definition of done:** the guide clearly connects business needs, engineering choices, analytics, and decisions.

## Phase 14 — Final Demonstration Walkthrough

- **Objective:** demonstrate the complete requirement-to-resolution flow.
- **Inputs:** validated product and interview guide.
- **Major tasks:** script scenarios, prepare reproducible setup, capture approved evidence, and rehearse recovery paths.
- **Expected outputs:** walkthrough script and supporting demonstration assets.
- **Validation criteria:** the demonstration runs from a clean state and all shown outputs are genuine.
- **Dependencies:** Phases 11–13.
- **Risks:** environment instability and demonstrations relying on precomputed unexplained results.
- **Definition of done:** the walkthrough reliably shows traceable business value and honest limitations.
