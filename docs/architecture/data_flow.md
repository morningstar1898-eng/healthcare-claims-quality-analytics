# Planned Data Flow

```text
Synthetic Sources
       |
       v
Bronze Delta Tables
       |
       v
Silver Validation
       |
       +--------------------+
       |                    |
       v                    v
Clean Records          Quality Exceptions
       |                    |
       v                    |
Gold Analytics              |
       |                    |
       v                    v
Power BI              Quality Issue Workflow
                            |
                            v
                        Dataverse
                            |
                            v
                        Power Apps
```

## Stage descriptions

1. **Source ingestion:** seeded synthetic claims and supporting entities are read under explicit source contracts. Ingestion records the source and load context.
2. **Raw preservation:** Bronze stores source values before business correction so loads can be reconciled, audited, and reprocessed.
3. **Cleansing:** Silver standardizes data types, code formats, dates, financial fields, and shared identifiers under documented rules.
4. **Validation:** reusable rules evaluate completeness, validity, uniqueness, referential integrity, business compliance, and timeliness.
5. **Exception handling:** each failure retains the affected record key, stable rule ID, severity, detection context, and disposition. Invalid data is not silently discarded. Whether a record proceeds to analytics depends on the rule policy.
6. **Dimensional modeling:** accepted and appropriately flagged records populate conformed dimensions and facts at approved grains. Quality facts remain analytically linkable to claims.
7. **Reporting:** Power BI consumes Gold data and governed measures for operations, quality, leadership, and investigation views.
8. **Operational resolution:** eligible exceptions create an idempotent issue in Dataverse. Reviewers use Power Apps to assign, investigate, document, and resolve it. Resolution status may be synchronized back for historical analytics.

Stable identifiers and run metadata will connect source rows, Bronze records, Silver results, Gold facts, rule failures, and operational issues. The exact integration method will be selected in Phase 10 based on available Power Platform and Databricks capabilities.
