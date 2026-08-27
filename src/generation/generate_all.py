"""One-command orchestration for Phase 2 synthetic data generation."""

import argparse
import logging
from pathlib import Path
from .generate_audits import generate_audits
from .generate_claims import generate_claims
from .generate_reference_entities import generate_business_units, generate_coders, generate_members, generate_providers, generate_quality_rules
from .generate_status_history import generate_status_history
from .generation_utils import load_config, make_rng, write_csv, write_json
from .inject_quality_defects import inject_quality_defects
from .validation import calculate_metrics, validate_generated_data

LOGGER = logging.getLogger(__name__)

def generate_dataset(config_path: Path, output_root: Path | None = None):
    config = load_config(config_path); data = config["data"]; project_root = config_path.resolve().parents[1]; output_root = output_root or project_root; rng = make_rng(data["seed"])
    LOGGER.info("Generating members, providers, coders, and business units...")
    members = generate_members(data["member_count"], rng); providers = generate_providers(data["provider_count"], rng); coders = generate_coders(data["coder_count"], rng); units = generate_business_units(); rules = generate_quality_rules()
    LOGGER.info("Generating %s valid base claims...", f"{data['target_claim_count']:,}")
    clean_claims = generate_claims(data["target_claim_count"], members, providers, coders, units, str(data["start_date"]), str(data["end_date"]), rng)
    assert clean_claims["member_id"].isin(members["member_id"]).all() and clean_claims["provider_id"].isin(providers["provider_id"]).all() and clean_claims["business_unit_id"].isin(units["business_unit_id"]).all() and clean_claims["claim_id"].is_unique
    LOGGER.info("Generating coding audits..."); audits = generate_audits(clean_claims, coders, data["audit_count"], rng)
    LOGGER.info("Generating claim status history..."); history = generate_status_history(clean_claims)
    LOGGER.info("Injecting controlled quality defects..."); claims, manifest = inject_quality_defects(clean_claims, rng)
    datasets = {"claims": claims, "members": members, "providers": providers, "coders": coders, "business_units": units, "coding_audits": audits, "claim_status_history": history, "quality_rules": rules, "defect_manifest": manifest}
    metrics = calculate_metrics(datasets, data["seed"]); LOGGER.info("Validating generated data..."); validate_generated_data(datasets, metrics, data["target_claim_count"])
    for name in ["claims", "members", "providers", "coders", "business_units", "coding_audits", "claim_status_history", "quality_rules"]:
        write_csv(datasets[name], output_root / "data" / "raw" / f"{name}.csv")
        write_csv(datasets[name].head(min(data["sample_row_count"], len(datasets[name]))), output_root / "data" / "sample" / f"{name}_sample.csv")
    write_csv(manifest, output_root / "data" / "reference" / "injected_quality_defects.csv"); write_json(metrics, output_root / "data" / "reference" / "generation_summary.json")
    LOGGER.info("Generation complete: %s claims, %s defects.", f"{len(claims):,}", f"{len(manifest):,}")
    return datasets, metrics

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--config", type=Path, default=Path("config/project_config.example.yaml")); args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s"); generate_dataset(args.config)

if __name__ == "__main__":
    main()
