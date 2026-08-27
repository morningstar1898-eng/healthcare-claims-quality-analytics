"""Source contract and row-count tests."""

EXPECTED_CLAIM_COLUMNS = {"claim_id", "member_id", "provider_id", "business_unit_id", "coder_id", "service_date", "received_date", "processed_date", "diagnosis_code", "procedure_code", "place_of_service", "billed_amount", "allowed_amount", "paid_amount", "claim_status", "denial_reason", "source_system", "claim_type", "units", "network_status", "manual_review_flag", "adjustment_flag"}

def test_configured_row_counts_and_claim_schema(generated):
    assert len(generated["claims"]) == 75000
    assert len(generated["members"]) == 12000
    assert len(generated["providers"]) == 750
    assert len(generated["coders"]) == 60
    assert len(generated["business_units"]) == 5
    assert len(generated["coding_audits"]) == 11000
    assert len(generated["claim_status_history"]) > 150000
    assert set(generated["claims"].columns) == EXPECTED_CLAIM_COLUMNS

def test_source_primary_keys_are_unique(generated):
    for dataset, key in [("claims", "claim_id"), ("members", "member_id"), ("providers", "provider_id"), ("coders", "coder_id"), ("business_units", "business_unit_id"), ("coding_audits", "audit_id"), ("claim_status_history", "history_id"), ("quality_rules", "rule_id")]:
        assert generated[dataset][key].is_unique
