"""Generate coding audits with controlled quality patterns."""

import numpy as np
import pandas as pd
from .reference_data import ELEVATED_AUDIT_BUSINESS_UNIT, ERROR_CATEGORIES

def generate_audits(claims: pd.DataFrame, coders: pd.DataFrame, count: int, rng: np.random.Generator) -> pd.DataFrame:
    selected = claims.iloc[rng.choice(len(claims), count, replace=False)].copy().reset_index(drop=True)
    progress = ((selected["service_date"] - pd.Timestamp("2024-01-01")).dt.days / 730).clip(0, 1)
    coder_data = selected[["coder_id"]].merge(coders[["coder_id", "team", "experience_band"]], on="coder_id", how="left")
    probability = 0.073 - 0.022 * progress.to_numpy()
    probability += np.where(selected["business_unit_id"].to_numpy() == ELEVATED_AUDIT_BUSINESS_UNIT, 0.065, 0)
    probability += np.where(coder_data["team"].to_numpy() == "Delta", 0.012, 0)
    probability += np.where(coder_data["experience_band"].to_numpy() == "<1 year", 0.020, 0)
    failed = rng.random(count) < probability
    categories = np.full(count, None, dtype=object)
    categories[failed] = rng.choice(ERROR_CATEGORIES, failed.sum(), p=[0.30, 0.25, 0.20, 0.08, 0.07, 0.06, 0.04])
    severity = np.full(count, None, dtype=object)
    severity[failed] = rng.choice(["Low", "Medium", "High", "Critical"], failed.sum(), p=[0.42, 0.38, 0.17, 0.03])
    expected_diagnosis = selected["diagnosis_code"].copy()
    expected_procedure = selected["procedure_code"].copy()
    expected_diagnosis.loc[failed & np.isin(categories, ["Diagnosis Selection", "Documentation", "Medical Necessity"])] = "Z99.89"
    expected_procedure.loc[failed & np.isin(categories, ["Procedure Selection", "Modifier", "Missing Information"])] = "99499"
    impact = np.zeros(count)
    impact[failed] = np.clip(rng.lognormal(4.1, 1.0, failed.sum()), 5, 12000)
    anchor = selected["processed_date"].fillna(selected["received_date"])
    return pd.DataFrame({
        "audit_id": [f"AUD{i:08d}" for i in range(1, count + 1)], "claim_id": selected["claim_id"], "coder_id": selected["coder_id"],
        "audit_date": anchor + pd.to_timedelta(rng.integers(7, 91, count), unit="D"), "submitted_diagnosis": selected["diagnosis_code"],
        "expected_diagnosis": expected_diagnosis, "submitted_procedure": selected["procedure_code"], "expected_procedure": expected_procedure,
        "audit_result": np.where(failed, "Fail", "Pass"), "error_category": categories, "severity": severity, "financial_impact": np.round(impact, 2),
    })
