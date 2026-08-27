"""Configuration, random-state, and output helpers."""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
import yaml

def load_config(path: Path) -> dict[str, Any]:
    """Load and validate generation configuration."""
    if not path.is_file():
        raise FileNotFoundError(f"Configuration not found: {path}")
    with path.open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    required = ("seed", "target_claim_count", "member_count", "provider_count", "coder_count", "audit_count", "start_date", "end_date", "sample_row_count")
    data = config.get("data", {})
    missing = [name for name in required if name not in data]
    if missing:
        raise ValueError(f"Missing required data configuration: {', '.join(missing)}")
    for name in ("seed", "target_claim_count", "member_count", "provider_count", "coder_count", "audit_count", "sample_row_count"):
        if not isinstance(data[name], int) or data[name] <= 0:
            raise ValueError(f"data.{name} must be a positive integer")
    if data["audit_count"] > data["target_claim_count"]:
        raise ValueError("data.audit_count cannot exceed data.target_claim_count")
    if pd.Timestamp(data["start_date"]) >= pd.Timestamp(data["end_date"]):
        raise ValueError("data.start_date must precede data.end_date")
    return config

def make_rng(seed: int) -> np.random.Generator:
    """Return the single controlled random generator for a run."""
    return np.random.default_rng(seed)

def write_csv(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, date_format="%Y-%m-%d")

def write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
