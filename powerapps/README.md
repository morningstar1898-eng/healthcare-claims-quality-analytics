# Claims Quality Review

The future Power Apps application will provide a consistent operational workflow for quality issues. Planned screens are Home, Issue Queue, Claim Detail, Issue Resolution, and Metrics.

Users will be able to search, filter, review, assign, update status, enter notes, and resolve issues. Planned statuses are `New`, `Under Review`, `Research Required`, and `Resolved`; allowed transitions and role permissions will be finalized before implementation.

Dataverse will manage mutable operational state such as assignment, status, resolution notes, and resolution time. The lakehouse remains the analytical system of record for claims, quality results, and historical reporting. No Power App or Dataverse table is built in Phase 1.
