"""Inject uncommon controlled claim defects and record exact ground truth."""

import numpy as np
import pandas as pd

def inject_quality_defects(claims: pd.DataFrame, rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    corrupted = claims.copy(deep=True)
    available = set(range(len(corrupted)))
    manifest = []
    defect_number = 1

    def choose(rate: float, source_biased: bool = False) -> np.ndarray:
        candidates = np.array(sorted(available))
        probabilities = None
        if source_biased:
            source_weights = corrupted.loc[candidates, "source_system"].map({"CLAIMS_CORE": 0.75, "LEGACY_ADJ": 1.35, "SPECIALTY_SYS": 1.0, "PARTNER_FEED": 1.9}).to_numpy()
            probabilities = source_weights / source_weights.sum()
        selected = rng.choice(candidates, max(1, round(len(corrupted) * rate)), replace=False, p=probabilities)
        available.difference_update(int(i) for i in selected)
        return selected

    def record(indices: np.ndarray, rule_id: str, defect_type: str, value: object) -> None:
        nonlocal defect_number
        for idx in indices:
            manifest.append({"defect_id": f"DEF{defect_number:08d}", "claim_id": corrupted.at[idx, "claim_id"], "rule_id": rule_id, "defect_type": defect_type, "injected_value": str(value), "expected_detection": True})
            defect_number += 1

    idx = choose(0.0045, source_biased=True); corrupted.loc[idx, "provider_id"] = pd.NA; record(idx, "DQ003", "missing_provider", "<null>")
    idx = choose(0.0040, source_biased=True); corrupted.loc[idx, "procedure_code"] = pd.NA; record(idx, "DQ004", "missing_procedure", "<null>")
    idx = choose(0.0040); sources = rng.choice(sorted(available), len(idx), replace=False); fields = ["member_id", "provider_id", "service_date", "procedure_code", "billed_amount", "allowed_amount", "paid_amount"]; corrupted.loc[idx, fields] = corrupted.loc[sources, fields].to_numpy(); record(idx, "DQ005", "duplicate_submission_signature", "copied matching signature")
    idx = choose(0.0015); corrupted.loc[idx, "claim_status"] = "UNKNOWN"; record(idx, "DQ006", "invalid_claim_status", "UNKNOWN")
    eligible = np.array([i for i in available if pd.notna(corrupted.at[i, "processed_date"])]); idx = rng.choice(eligible, round(len(corrupted) * 0.003), replace=False); available.difference_update(int(i) for i in idx); corrupted.loc[idx, "processed_date"] = corrupted.loc[idx, "service_date"] - pd.to_timedelta(1, unit="D"); record(idx, "DQ007", "invalid_date_sequence", "processed before service")
    idx = choose(0.0020); corrupted.loc[idx, "paid_amount"] = -corrupted.loc[idx, "paid_amount"].clip(lower=10).abs(); record(idx, "DQ008", "negative_paid_amount", "negative")
    idx = choose(0.0030); corrupted.loc[idx, "paid_amount"] = (corrupted.loc[idx, "allowed_amount"] + rng.uniform(5, 250, len(idx))).round(2); record(idx, "DQ009", "paid_exceeds_allowed", "paid > allowed")
    idx = choose(0.0030); corrupted.loc[idx, "member_id"] = [f"UNKNOWN_MBR_{i:05d}" for i in range(len(idx))]; record(idx, "DQ010", "unknown_member", "unknown reference")
    idx = choose(0.0030); corrupted.loc[idx, "provider_id"] = [f"UNKNOWN_PRV_{i:05d}" for i in range(len(idx))]; record(idx, "DQ011", "unknown_provider", "unknown reference")
    idx = choose(0.0020); corrupted.loc[idx, "business_unit_id"] = "BU999"; record(idx, "DQ012", "unknown_business_unit", "BU999")
    idx = choose(0.0035, source_biased=True); corrupted.loc[idx, "procedure_code"] = "BAD-CPT"; record(idx, "DQ013", "invalid_procedure_format", "BAD-CPT")
    idx = choose(0.0035, source_biased=True); corrupted.loc[idx, "diagnosis_code"] = "INVALID!"; record(idx, "DQ014", "invalid_diagnosis_format", "INVALID!")
    return corrupted, pd.DataFrame.from_records(manifest)
