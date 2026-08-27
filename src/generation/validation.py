"""Generation acceptance validation and measured summary metrics."""

from datetime import datetime, timezone
from typing import Any
import pandas as pd
from .reference_data import ELEVATED_AUDIT_BUSINESS_UNIT, HIGH_DENIAL_PROVIDER_GROUP

def calculate_metrics(datasets: dict[str, pd.DataFrame], seed: int) -> dict[str, Any]:
    claims, audits, providers = datasets["claims"], datasets["coding_audits"], datasets["providers"]
    valid = claims["processed_date"].notna() & (claims["processed_date"] >= claims["received_date"])
    durations = (claims.loc[valid, "processed_date"] - claims.loc[valid, "received_date"]).dt.days
    manual = claims.loc[valid, "manual_review_flag"]
    audit_by_unit = audits.merge(claims[["claim_id", "business_unit_id"]], on="claim_id", how="left").groupby("business_unit_id")["audit_result"].apply(lambda s: (s == "Fail").mean())
    provider_denials = claims.merge(providers[["provider_id", "provider_group"]], on="provider_id", how="left").groupby("provider_group")["claim_status"].apply(lambda s: (s == "Denied").mean())
    dates = pd.to_datetime(audits["audit_date"]); midpoint = dates.median()
    failed_categories = audits.loc[audits["audit_result"] == "Fail", "error_category"].value_counts(normalize=True)
    defect_counts = datasets["defect_manifest"]["rule_id"].value_counts().sort_index().to_dict()
    source_defect_rules = ["DQ003", "DQ004", "DQ013", "DQ014"]
    source_defects = datasets["defect_manifest"].loc[lambda d: d["rule_id"].isin(source_defect_rules)].merge(claims[["claim_id", "source_system"]], on="claim_id")
    source_counts = claims.groupby("source_system").size()
    source_defect_rates = source_defects.groupby("source_system").size().div(source_counts)
    monthly = claims.assign(month=claims["service_date"].dt.to_period("M").astype(str)).groupby("month").size().to_dict()
    valid_units = claims["business_unit_id"].isin(["BU001", "BU002", "BU003", "BU004", "BU005"])
    mean_billed_by_unit = claims.loc[valid_units].groupby("business_unit_id")["billed_amount"].mean()
    denied_claims = claims[claims["claim_status"] == "Denied"]
    winter_values = [value for month, value in monthly.items() if month[-2:] in {"01", "02", "11", "12"}]
    summer_values = [value for month, value in monthly.items() if month[-2:] in {"06", "07", "08"}]
    return {
        "seed": seed, "generated_at": datetime.now(timezone.utc).isoformat(), "claim_count": len(claims), "member_count": len(datasets["members"]),
        "provider_count": len(providers), "coder_count": len(datasets["coders"]), "business_unit_count": len(datasets["business_units"]),
        "audit_count": len(audits), "status_history_count": len(datasets["claim_status_history"]), "quality_rule_count": len(datasets["quality_rules"]),
        "defect_count": len(datasets["defect_manifest"]), "overall_denial_rate": round((claims["claim_status"] == "Denied").mean(), 6),
        "overall_audit_failure_rate": round((audits["audit_result"] == "Fail").mean(), 6), "manual_review_rate": round(claims["manual_review_flag"].mean(), 6),
        "average_processing_days": round(float(durations.mean()), 3), "median_processing_days": round(float(durations.median()), 3),
        "manual_review_mean_processing_days": round(float(durations[manual].mean()), 3), "manual_review_median_processing_days": round(float(durations[manual].median()), 3),
        "non_manual_mean_processing_days": round(float(durations[~manual].mean()), 3), "non_manual_median_processing_days": round(float(durations[~manual].median()), 3),
        "elevated_unit": ELEVATED_AUDIT_BUSINESS_UNIT, "audit_failure_rate_by_business_unit": {k: round(v, 6) for k, v in audit_by_unit.items()},
        "high_denial_provider_group": HIGH_DENIAL_PROVIDER_GROUP, "denial_rate_by_provider_group": {str(k): round(v, 6) for k, v in provider_denials.items()},
        "early_period_audit_failure_rate": round((audits.loc[dates <= midpoint, "audit_result"] == "Fail").mean(), 6),
        "late_period_audit_failure_rate": round((audits.loc[dates > midpoint, "audit_result"] == "Fail").mean(), 6),
        "top_three_error_category_share": round(float(failed_categories.head(3).sum()), 6), "defect_counts_by_rule": {k: int(v) for k, v in defect_counts.items()},
        "defect_rates_by_rule": {k: round(v / len(claims), 6) for k, v in defect_counts.items()},
        "selected_source_defect_rates": {k: round(float(v), 6) for k, v in source_defect_rates.items()},
        "mean_billed_amount_by_business_unit": {k: round(float(v), 2) for k, v in mean_billed_by_unit.items()},
        "complex_to_other_mean_billed_ratio": round(float(mean_billed_by_unit["BU005"] / mean_billed_by_unit.drop("BU005").mean()), 3),
        "denied_claim_zero_payment_share": round(float((denied_claims["paid_amount"] == 0).mean()), 6),
        "winter_to_summer_average_volume_ratio": round(float((sum(winter_values) / len(winter_values)) / (sum(summer_values) / len(summer_values))), 3),
        "monthly_claim_volume": {k: int(v) for k, v in monthly.items()},
        "date_sequence_violation_count": int((claims["processed_date"].notna() & (claims["processed_date"] < claims["received_date"])).sum()),
        "negative_paid_count": int((claims["paid_amount"] < 0).sum()), "paid_exceeds_allowed_count": int((claims["paid_amount"] > claims["allowed_amount"]).sum()),
        "allowed_exceeds_billed_count": int((claims["allowed_amount"] > claims["billed_amount"]).sum()),
    }

def validate_generated_data(datasets: dict[str, pd.DataFrame], metrics: dict[str, Any], target: int) -> None:
    assert len(datasets["claims"]) == target
    for name, key in [("members", "member_id"), ("providers", "provider_id"), ("coders", "coder_id"), ("coding_audits", "audit_id"), ("claim_status_history", "history_id")]:
        assert datasets[name][key].is_unique
    assert len(datasets["defect_manifest"]) == sum(metrics["defect_counts_by_rule"].values())
    rates = metrics["audit_failure_rate_by_business_unit"]; others = [v for k, v in rates.items() if k != metrics["elevated_unit"]]
    assert rates[metrics["elevated_unit"]] >= sum(others) / len(others) + 0.035
    denials = metrics["denial_rate_by_provider_group"]
    assert denials[metrics["high_denial_provider_group"]] >= metrics["overall_denial_rate"] + 0.035
    assert metrics["manual_review_median_processing_days"] >= metrics["non_manual_median_processing_days"] + 4
    assert metrics["late_period_audit_failure_rate"] < metrics["early_period_audit_failure_rate"]
    assert metrics["top_three_error_category_share"] >= 0.65
    assert metrics["complex_to_other_mean_billed_ratio"] >= 1.75
    assert metrics["denied_claim_zero_payment_share"] >= 0.98
    assert 1.10 <= metrics["winter_to_summer_average_volume_ratio"] <= 1.40
    assert metrics["allowed_exceeds_billed_count"] == 0
