"""Non-brittle acceptance tests for intended analytical tendencies."""

def test_elevated_business_unit_quality_pattern(summary):
    rates = summary["audit_failure_rate_by_business_unit"]
    baseline = sum(rates[key] for key in ["BU001", "BU002", "BU003", "BU004"]) / 4
    assert rates["BU005"] > baseline + 0.035

def test_provider_group_denial_pattern(summary):
    target = summary["denial_rate_by_provider_group"][summary["high_denial_provider_group"]]
    assert target > summary["overall_denial_rate"] + 0.035

def test_manual_review_processing_pattern(summary):
    assert summary["manual_review_median_processing_days"] >= summary["non_manual_median_processing_days"] + 4

def test_quality_improves_and_errors_are_concentrated(summary):
    assert summary["late_period_audit_failure_rate"] < summary["early_period_audit_failure_rate"]
    assert summary["top_three_error_category_share"] >= 0.65

def test_seasonality_is_visible_but_not_extreme(summary):
    monthly = summary["monthly_claim_volume"]
    winter = sum(value for month, value in monthly.items() if month[-2:] in {"01", "02", "11", "12"}) / 8
    summer = sum(value for month, value in monthly.items() if month[-2:] in {"06", "07", "08"}) / 6
    assert winter > summer * 1.10
    assert max(monthly.values()) < min(monthly.values()) * 1.5

def test_complex_claim_cost_and_denied_payment_patterns(summary):
    assert summary["complex_to_other_mean_billed_ratio"] >= 1.75
    assert summary["denied_claim_zero_payment_share"] >= 0.98
