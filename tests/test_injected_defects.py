"""Ground-truth manifest tests."""

def test_every_manifest_rule_exists_and_manifest_ids_are_unique(generated):
    assert generated["manifest"]["defect_id"].is_unique
    assert set(generated["manifest"]["rule_id"]).issubset(set(generated["quality_rules"]["rule_id"]))
    assert generated["manifest"]["expected_detection"].all()

def test_measured_financial_and_date_defects_match_manifest(generated):
    claims, manifest = generated["claims"], generated["manifest"]
    assert (claims["paid_amount"] < 0).sum() == (manifest["rule_id"] == "DQ008").sum()
    assert (claims["paid_amount"] > claims["allowed_amount"]).sum() == (manifest["rule_id"] == "DQ009").sum()
    dates = claims.assign(received_date=lambda d: __import__("pandas").to_datetime(d["received_date"]), processed_date=lambda d: __import__("pandas").to_datetime(d["processed_date"]))
    assert (dates["processed_date"] < dates["received_date"]).sum() == (manifest["rule_id"] == "DQ007").sum()

def test_defects_are_uncommon(generated):
    assert len(generated["manifest"]) / len(generated["claims"]) < 0.05
