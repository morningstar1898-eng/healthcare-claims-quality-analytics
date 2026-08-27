"""Generate non-identifying reference and dimension-like entities."""

import numpy as np
import pandas as pd
from .reference_data import BUSINESS_UNITS, PROVIDER_GROUPS, QUALITY_RULES, SPECIALTIES, SPECIALTY_WEIGHTS

STATES = ["CA", "TX", "FL", "NY", "IL", "PA", "OH", "GA", "NC", "MI"]

def generate_business_units() -> pd.DataFrame:
    return pd.DataFrame(BUSINESS_UNITS, columns=["business_unit_id", "business_unit_name", "region", "operation_type"])

def generate_members(count: int, rng: np.random.Generator) -> pd.DataFrame:
    effective = pd.Timestamp("2022-01-01") + pd.to_timedelta(rng.integers(0, 730, count), unit="D")
    terminated = rng.random(count) < 0.16
    termination = pd.Series(effective + pd.to_timedelta(rng.integers(365, 1460, count), unit="D")).where(terminated, pd.NaT)
    return pd.DataFrame({
        "member_id": [f"MBR{i:07d}" for i in range(1, count + 1)],
        "age_band": rng.choice(["0-17", "18-34", "35-49", "50-64", "65+"], count, p=[0.16, 0.20, 0.22, 0.25, 0.17]),
        "gender": rng.choice(["F", "M", "U"], count, p=[0.505, 0.485, 0.01]),
        "state": rng.choice(STATES, count, p=[0.16, 0.13, 0.11, 0.11, 0.09, 0.08, 0.08, 0.08, 0.08, 0.08]),
        "plan_type": rng.choice(["Commercial HMO", "Commercial PPO", "Medicare Advantage", "Medicaid Managed Care"], count, p=[0.27, 0.34, 0.22, 0.17]),
        "effective_date": effective, "termination_date": termination,
    })

def generate_providers(count: int, rng: np.random.Generator) -> pd.DataFrame:
    return pd.DataFrame({
        "provider_id": [f"PRV{i:06d}" for i in range(1, count + 1)],
        "provider_type": rng.choice(["Individual", "Facility", "Group"], count, p=[0.55, 0.20, 0.25]),
        "specialty": rng.choice(SPECIALTIES, count, p=SPECIALTY_WEIGHTS),
        "state": rng.choice(STATES, count),
        "network_status": rng.choice(["In Network", "Out of Network"], count, p=[0.86, 0.14]),
        "provider_group": rng.choice(PROVIDER_GROUPS, count, p=[0.20, 0.18, 0.14, 0.16, 0.17, 0.15]),
    })

def generate_coders(count: int, rng: np.random.Generator) -> pd.DataFrame:
    return pd.DataFrame({
        "coder_id": [f"CDR{i:04d}" for i in range(1, count + 1)],
        "team": rng.choice(["Alpha", "Bravo", "Delta", "Echo"], count, p=[0.27, 0.25, 0.23, 0.25]),
        "experience_band": rng.choice(["<1 year", "1-3 years", "3-5 years", "5+ years"], count, p=[0.13, 0.33, 0.26, 0.28]),
        "active_flag": rng.choice([True, False], count, p=[0.94, 0.06]),
    })

def generate_quality_rules() -> pd.DataFrame:
    return pd.DataFrame(QUALITY_RULES, columns=["rule_id", "rule_name", "rule_category", "description", "severity", "is_active"])
