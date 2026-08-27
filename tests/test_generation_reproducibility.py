"""Small deterministic generation checks."""

from src.generation.generate_claims import generate_claims
from src.generation.generate_reference_entities import generate_business_units, generate_coders, generate_members, generate_providers
from src.generation.generation_utils import make_rng

def _small_claim_keys(seed: int):
    rng = make_rng(seed)
    members = generate_members(100, rng); providers = generate_providers(30, rng); coders = generate_coders(12, rng)
    claims = generate_claims(250, members, providers, coders, generate_business_units(), "2024-01-01", "2025-12-31", rng)
    return claims[["claim_id", "member_id", "provider_id", "service_date", "paid_amount"]]

def test_same_seed_produces_identical_claim_keys():
    assert _small_claim_keys(42).equals(_small_claim_keys(42))

def test_different_seed_changes_generated_values():
    assert not _small_claim_keys(42).equals(_small_claim_keys(43))
