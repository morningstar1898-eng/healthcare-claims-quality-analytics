# Stakeholder Requirements

Priorities use Must, Should, and Could. Acceptance criteria describe future testable outcomes and are not claims of current functionality.

## Requirement OPS-01

**Stakeholder:** Claims Operations Manager
**Business problem:** Processing delays are visible only after manual reconciliation.
**Business question:** Which operational units have the longest claim processing time?
**Requirement:** Report claim volume and turnaround by business unit, period, and status.
**Technical translation:** Create claim turnaround measures from received and processed dates at claim grain, summarized by `DimBusinessUnit` and `DimDate`, with an explicit open-claim policy.
**Acceptance criteria:** For a controlled fixture, counts and average/median processing days match independently calculated values; users can filter by period and unit; null processing dates are handled as documented.
**Priority:** Must

## Requirement OPS-02

**Stakeholder:** Claims Operations Manager
**Business problem:** Workload and denial bottlenecks are not comparable across units.
**Business question:** Where are claim backlogs and denial rates concentrated?
**Requirement:** Provide trend and unit comparisons for received, processed, open, and denied claims.
**Technical translation:** Define status, denial, and backlog measures over conformed claim facts and snapshot or aging logic where required.
**Acceptance criteria:** Measures reconcile to governed SQL; report filters do not double count claims; backlog timing is clearly labeled.
**Priority:** Must

## Requirement QUAL-01

**Stakeholder:** Coding / Quality Manager
**Business problem:** Recurring coding problems are reviewed case by case without trend context.
**Business question:** Which coding-error categories are increasing?
**Requirement:** Analyze monthly error rate, volume, category, severity, and financial impact.
**Technical translation:** Create `FactClaimQuality` at one audit/evaluation per row, linked to claim, date, coder where appropriate, and error-category attributes.
**Acceptance criteria:** Monthly numerator and denominator definitions are documented; known test audits produce expected rates; category trends can be filtered by severity and unit.
**Priority:** Must

## Requirement QUAL-02

**Stakeholder:** Coding / Quality Manager
**Business problem:** Data defects are tracked inconsistently and cannot be compared by rule.
**Business question:** Which quality rules fail most often and with the greatest impact?
**Requirement:** Persist each rule failure and summarize failure rate, affected records, severity, and impact.
**Technical translation:** Create `FactDataQualityIssue` at one rule failure per row with stable rule, claim, run, severity, and disposition keys.
**Acceptance criteria:** Controlled invalid records trigger the intended failures; valid controls do not; aggregate failure counts reconcile to detail.
**Priority:** Must

## Requirement ANA-01

**Stakeholder:** Data Analyst
**Business problem:** Analysts repeatedly cleanse extracts and cannot trace metric differences.
**Business question:** Can analyses use consistent records and definitions with source lineage?
**Requirement:** Publish reusable conformed datasets, a metric catalog, and traceable exception data.
**Technical translation:** Preserve raw Bronze values, centralize Silver transformations, publish explicit Gold grains, and retain source/load/rule identifiers.
**Acceptance criteria:** A sampled Gold claim traces to its source load and transformation path; shared metrics have one documented definition; no production analytics query depends directly on raw columns without justification.
**Priority:** Must

## Requirement ANA-02

**Stakeholder:** Data Analyst
**Business problem:** Unusual provider denial patterns require time-consuming custom extracts.
**Business question:** Which providers show denial patterns materially different from relevant peers?
**Requirement:** Support provider denial analysis by specialty, network status, period, and minimum volume.
**Technical translation:** Link `FactClaims` to `DimProvider` and define volume safeguards and peer-group comparison logic before advanced analysis.
**Acceptance criteria:** Provider rates reconcile to claim detail; low-volume behavior is clearly flagged; peer definition and exclusions are documented.
**Priority:** Should

## Requirement LEAD-01

**Stakeholder:** Senior Leadership
**Business problem:** Leaders receive separate operational, quality, and financial reports with no common prioritization view.
**Business question:** Where should improvement resources be focused?
**Requirement:** Present leadership KPIs and trends combining quality, denial, processing, and financial measures without creating an unsupported composite score.
**Technical translation:** Build governed Gold measures and an executive semantic-model page with drill paths to unit, error, and provider context.
**Acceptance criteria:** Total Claims, Total Paid, Denial Rate, Average Processing Time, Coding Accuracy, Data Quality Error Rate, and Open Quality Issues reconcile to validated queries; material trends are accessible without claim-level PHI.
**Priority:** Must

## Requirement LEAD-02

**Stakeholder:** Senior Leadership
**Business problem:** Reported improvement can reflect volume changes rather than true rate changes.
**Business question:** Are quality and operational outcomes improving over comparable periods?
**Requirement:** Provide period-over-period values with stable denominators and visible context.
**Technical translation:** Implement date dimensions, comparable-period measures, volume context, and documented incomplete-period handling.
**Acceptance criteria:** Known period fixtures produce expected changes; incomplete periods are labeled or excluded by policy; users can see both rates and counts.
**Priority:** Should

## Requirement REV-01

**Stakeholder:** Quality Reviewer
**Business problem:** Flagged claims are investigated through inconsistent manual methods.
**Business question:** What issues are assigned to me, what evidence caused each flag, and what action is required?
**Requirement:** Provide a structured issue queue with claim context, rule evidence, ownership, status, notes, and resolution time.
**Technical translation:** Create a Dataverse issue entity and Power Apps queue/detail/resolution screens; pass stable claim and rule references from the lakehouse.
**Acceptance criteria:** A reviewer can filter, claim or receive an assignment, inspect synthetic claim context, add notes, transition through allowed statuses, and resolve an issue with an auditable timestamp.
**Priority:** Must

## Requirement REV-02

**Stakeholder:** Quality Reviewer
**Business problem:** Duplicate alerts cause repeated investigation.
**Business question:** Has this claim-rule failure already produced an active issue?
**Requirement:** Prevent duplicate active workflow issues for the same governed failure.
**Technical translation:** Define a stable integration key and idempotent issue upsert policy, including repeat-detection behavior.
**Acceptance criteria:** Replaying the same quality output does not create another issue; a materially new failure follows documented reopen/new-issue policy.
**Priority:** Must
