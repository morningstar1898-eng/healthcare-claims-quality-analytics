"""Generate valid base claims with intentional business tendencies."""

import numpy as np
import pandas as pd
from .reference_data import DENIAL_REASONS, DIAGNOSIS_CODES, HIGH_DENIAL_PROVIDER_GROUP, PLACES_OF_SERVICE, PROCEDURE_CODES

def _seasonal_dates(count: int, start: pd.Timestamp, end: pd.Timestamp, rng: np.random.Generator) -> pd.DatetimeIndex:
    months = pd.period_range(start, end, freq="M")
    weights = np.array([1.12 if m.month in (1, 2, 11, 12) else 0.91 if m.month in (6, 7, 8) else 1.0 for m in months])
    selected = rng.choice(len(months), count, p=weights / weights.sum())
    day_offsets = np.array([rng.integers(0, months[int(i)].days_in_month) for i in selected], dtype="timedelta64[D]")
    month_starts = months.to_timestamp().to_numpy(dtype="datetime64[D]")
    return pd.DatetimeIndex(month_starts[selected] + day_offsets)

def generate_claims(count: int, members: pd.DataFrame, providers: pd.DataFrame, coders: pd.DataFrame, business_units: pd.DataFrame, start_date: str, end_date: str, rng: np.random.Generator) -> pd.DataFrame:
    service_dates = _seasonal_dates(count, pd.Timestamp(start_date), pd.Timestamp(end_date), rng)
    selected_providers = providers.iloc[rng.integers(0, len(providers), count)].reset_index(drop=True)
    units = rng.choice(business_units["business_unit_id"], count, p=[0.30, 0.23, 0.20, 0.15, 0.12])
    manual = rng.random(count) < np.where(units == "BU005", 0.22, 0.105)
    received = service_dates + pd.to_timedelta(rng.integers(0, 5, count), unit="D")
    duration = np.where(manual, np.clip(np.rint(rng.gamma(3.0, 3.2, count) + 4), 5, 28), np.clip(rng.poisson(3.1, count) + 1, 1, 10)).astype(int)
    processed = pd.Series(received + pd.to_timedelta(duration, unit="D"))
    denial_probability = 0.068 + np.where(selected_providers["provider_group"].to_numpy() == HIGH_DENIAL_PROVIDER_GROUP, 0.075, 0) + np.where(selected_providers["network_status"].to_numpy() == "Out of Network", 0.025, 0)
    denied = rng.random(count) < denial_probability
    pending = (~denied) & (rng.random(count) < 0.025)
    adjusted = (~denied) & (~pending) & (rng.random(count) < 0.055)
    statuses = np.where(denied, "Denied", np.where(pending, "Pending", np.where(adjusted, "Adjusted", "Paid")))
    processed = processed.where(~pending, pd.NaT)
    specialty = selected_providers["specialty"].to_numpy()
    factor = np.where(units == "BU005", 2.35, 1.0) * np.where(np.isin(specialty, ["General Surgery", "Cardiology", "Orthopedics"]), 1.55, 1.0)
    billed = np.clip(rng.lognormal(5.45, 0.92, count) * factor, 35, 85000)
    allowed = billed * rng.uniform(0.48, 0.82, count)
    paid = allowed * rng.uniform(0.76, 1.0, count)
    paid = np.where(denied | pending, 0.0, paid)
    paid = np.where(adjusted, allowed * rng.uniform(0.35, 0.78, count), paid)
    reasons = np.full(count, None, dtype=object)
    normal_weights = [0.20, 0.18, 0.12, 0.08, 0.12, 0.12, 0.07, 0.07, 0.04]
    high_weights = [0.31, 0.29, 0.08, 0.05, 0.08, 0.08, 0.04, 0.04, 0.03]
    for idx in np.flatnonzero(denied):
        weights = high_weights if selected_providers.at[idx, "provider_group"] == HIGH_DENIAL_PROVIDER_GROUP else normal_weights
        reasons[idx] = rng.choice(DENIAL_REASONS, p=weights)
    return pd.DataFrame({
        "claim_id": [f"CLM{i:09d}" for i in range(1, count + 1)], "member_id": rng.choice(members["member_id"], count),
        "provider_id": selected_providers["provider_id"], "business_unit_id": units, "coder_id": rng.choice(coders.loc[coders["active_flag"], "coder_id"], count),
        "service_date": service_dates, "received_date": received, "processed_date": processed, "diagnosis_code": rng.choice(DIAGNOSIS_CODES, count),
        "procedure_code": rng.choice(PROCEDURE_CODES, count), "place_of_service": rng.choice(PLACES_OF_SERVICE, count, p=[0.52, 0.18, 0.14, 0.07, 0.09]),
        "billed_amount": np.round(billed, 2), "allowed_amount": np.round(allowed, 2), "paid_amount": np.round(paid, 2), "claim_status": statuses,
        "denial_reason": reasons, "source_system": rng.choice(["CLAIMS_CORE", "LEGACY_ADJ", "SPECIALTY_SYS", "PARTNER_FEED"], count, p=[0.58, 0.17, 0.16, 0.09]),
        "claim_type": rng.choice(["Professional", "Institutional"], count, p=[0.72, 0.28]), "units": np.clip(rng.poisson(1.2, count) + 1, 1, 12),
        "network_status": selected_providers["network_status"], "manual_review_flag": manual, "adjustment_flag": adjusted,
    })
