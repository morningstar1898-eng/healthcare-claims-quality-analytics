# Synthetic Source Data Dictionary

Types describe CSV logical types before ingestion. All identifiers are synthetic. Nullable means a clean source value may be absent; controlled defects can additionally violate expectations.

## claims.csv

Grain: one submitted claim. `claim_id` is the synthetic business key. Member, provider, unit, and coder fields are foreign-key-style references.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| claim_id | string | No | CLM000000001 | Synthetic claim business key |
| member_id | string | No | MBR0000001 | Member reference; unknown values may be injected |
| provider_id | string | Yes | PRV000001 | Rendering/billing provider reference |
| business_unit_id | string | No | BU001 | Operational ownership reference |
| coder_id | string | No | CDR0001 | Coder reference |
| service_date | date | No | 2024-01-15 | Date synthetic service occurred |
| received_date | date | No | 2024-01-17 | Date claim entered processing |
| processed_date | date | Yes | 2024-01-21 | Final processing date; pending claims may be null |
| diagnosis_code | string | No | E11.9 | Plausible, non-authoritative diagnosis-like code |
| procedure_code | string | Yes | 99213 | Plausible, non-authoritative procedure-like code |
| place_of_service | string | No | 11 | Controlled service setting code |
| billed_amount | decimal(12,2) | No | 245.67 | Submitted synthetic charge |
| allowed_amount | decimal(12,2) | No | 166.21 | Simulated contract-allowed amount |
| paid_amount | decimal(12,2) | No | 149.86 | Simulated payment; normally no greater than allowed |
| claim_status | string | No | Paid | Final/current controlled status |
| denial_reason | string | Yes | Missing Documentation | Controlled reason, normally populated only for denials |
| source_system | string | No | CLAIMS_CORE | Synthetic originating platform |
| claim_type | string | No | Professional | Professional or institutional classification |
| units | integer | No | 2 | Submitted service units |
| network_status | string | No | In Network | Provider network status captured at claim time |
| manual_review_flag | boolean | No | true | Whether claim entered manual review |
| adjustment_flag | boolean | No | false | Whether claim had an adjusted outcome |

## members.csv

Grain: one synthetic member; `member_id` is the business key. No direct identifiers are generated.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| member_id | string | No | MBR0000001 | Synthetic member business key |
| age_band | string | No | 50-64 | Non-identifying age category |
| gender | string | No | U | Synthetic F, M, or unknown category |
| state | string | No | IL | Two-character synthetic residence state |
| plan_type | string | No | Commercial PPO | Simplified coverage product |
| effective_date | date | No | 2022-05-04 | Simplified coverage start |
| termination_date | date | Yes | 2025-06-30 | Simplified coverage end |

## providers.csv

Grain: one synthetic provider; `provider_id` is the business key.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| provider_id | string | No | PRV000001 | Synthetic provider business key |
| provider_type | string | No | Individual | Individual, facility, or group classification |
| specialty | string | No | Cardiology | Simplified clinical specialty category |
| state | string | No | TX | Synthetic practice state |
| network_status | string | No | In Network | Contract network category |
| provider_group | string | No | Northstar Medical Group | Synthetic organizational grouping |

## coders.csv

Grain: one synthetic coder; `coder_id` is the business key. No employee names are generated.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| coder_id | string | No | CDR0001 | Synthetic coder business key |
| team | string | No | Alpha | Operational coding team |
| experience_band | string | No | 3-5 years | Non-identifying tenure band |
| active_flag | boolean | No | true | Whether coder is active in the reference source |

## business_units.csv

Grain: one operational unit; `business_unit_id` is the business key.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| business_unit_id | string | No | BU005 | Synthetic unit business key |
| business_unit_name | string | No | Complex Claims | Display name |
| region | string | No | National | Simplified operating region |
| operation_type | string | No | Complex | Work specialization |

## coding_audits.csv

Grain: one claim audit/evaluation; `audit_id` is the business key and claim/coder IDs are foreign-key-style references.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| audit_id | string | No | AUD00000001 | Synthetic audit business key |
| claim_id | string | No | CLM000000001 | Audited claim reference |
| coder_id | string | No | CDR0001 | Evaluated coder reference |
| audit_date | date | No | 2024-03-15 | Evaluation date |
| submitted_diagnosis | string | No | E11.9 | Code present on claim at audit creation |
| expected_diagnosis | string | No | Z99.89 | Synthetic expected comparison value |
| submitted_procedure | string | No | 99213 | Procedure present at audit creation |
| expected_procedure | string | No | 99499 | Synthetic expected comparison value |
| audit_result | string | No | Fail | Pass or Fail outcome |
| error_category | string | Yes | Diagnosis Selection | Null for passes; controlled category for failures |
| severity | string | Yes | Medium | Null for passes; failure severity |
| financial_impact | decimal(12,2) | No | 74.29 | Estimated synthetic impact; zero for passes |

## claim_status_history.csv

Grain: one status transition for a claim; `history_id` is the business key.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| history_id | string | No | HST0000000001 | Synthetic transition key |
| claim_id | string | No | CLM000000001 | Claim reference |
| status | string | No | Adjudicating | Lifecycle state |
| status_timestamp | date | No | 2024-01-19 | Simplified transition date |
| sequence_number | integer | No | 3 | Order within claim lifecycle |

## quality_rules.csv

Grain: one planned quality rule; `rule_id` is the business key. This is reference metadata, not an executed rule result.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| rule_id | string | No | DQ007 | Stable quality-rule key |
| rule_name | string | No | Invalid Date Sequence | Short rule label |
| rule_category | string | No | Validity | Quality dimension/category |
| description | string | No | Dates are not in logical order. | Future rule intent |
| severity | string | No | High | Default issue severity |
| is_active | boolean | No | true | Planned activation state |

## injected_quality_defects.csv

Grain: one deliberately injected defect. This testing-only manifest is not a production source or operational issue table.

| Field | Type | Nullable | Example | Description and business meaning |
|---|---|---:|---|---|
| defect_id | string | No | DEF00000001 | Synthetic manifest business key |
| claim_id | string | No | CLM000000001 | Corrupted claim reference |
| rule_id | string | No | DQ003 | Expected future rule reference |
| defect_type | string | No | missing_provider | Injection mechanism label |
| injected_value | string | No | `<null>` | Human-readable corrupted value description |
| expected_detection | boolean | No | true | Ground-truth expectation for future validation |
