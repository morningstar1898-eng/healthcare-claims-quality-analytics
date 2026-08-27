"""Relationship and clean financial behavior tests."""

def test_audits_and_history_reference_intended_claims(generated):
    claim_ids = set(generated["claims"]["claim_id"])
    assert set(generated["coding_audits"]["claim_id"]).issubset(claim_ids)
    assert set(generated["claim_status_history"]["claim_id"]).issubset(claim_ids)

def test_only_manifested_claim_reference_defects_exist(generated):
    claims = generated["claims"]
    manifested = generated["manifest"].groupby("rule_id")["claim_id"].apply(set)
    assert set(claims.loc[~claims["member_id"].isin(generated["members"]["member_id"]), "claim_id"]) == manifested["DQ010"]
    unknown_provider = claims["provider_id"].notna() & ~claims["provider_id"].isin(generated["providers"]["provider_id"])
    assert set(claims.loc[unknown_provider, "claim_id"]) == manifested["DQ011"]

def test_allowed_amount_never_exceeds_billed(generated):
    claims = generated["claims"]
    assert not (claims["allowed_amount"] > claims["billed_amount"]).any()
