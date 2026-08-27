# Synthetic Data Generation

## Purpose and safety

The Phase 2 generator creates reproducible healthcare-claims source data for later engineering, quality, analytics, and workflow phases. Every record is artificial. It generates no names, exact birth dates, addresses, phone numbers, email addresses, Social Security numbers, or real medical record numbers. The records do not represent patients and must not be used for clinical or billing decisions.

## Architecture and seed strategy

`src/generation/generate_all.py` is the entry point. It loads validated YAML configuration, creates one NumPy random generator from the configured seed, generates reference entities and valid base claims, validates base relationships, generates audits and lifecycle history, injects controlled defects in a separate pass, validates measured outcomes, and writes outputs.

The run order and centralized random state are part of the reproducibility contract. Seed 42 and the committed configuration produce the same synthetic record values when library behavior is unchanged. `generated_at` records the execution time and is intentionally not deterministic.

```bash
python -m src.generation.generate_all
python -m pytest -q
```

Full files are written to `data/raw/`, testing ground truth and metrics to `data/reference/`, and 250-row demonstrations to `data/sample/`. Raw files are ignored by Git; samples, the manifest, and generation summary are versioned.

## Major distributions and intended tendencies

- Service dates cover 2024-01-01 through 2025-12-31. Winter month selection is mildly more likely and summer selection mildly less likely.
- Most claims are paid; denied, adjusted, and pending claims use smaller controlled probabilities.
- Billed amounts follow a right-skewed log-normal distribution. Contractual allowed ratios and payment ratios usually preserve `billed >= allowed >= paid`.
- Complex Claims and selected higher-cost specialties receive multiplicative cost factors.
- Manual-review claims use a longer gamma-based duration distribution; other claims use a shorter Poisson-based duration.
- Complex Claims receives a higher audit-failure probability. Failure probability decreases modestly across the two-year service period.
- Northstar Medical Group receives a higher denial probability and greater exposure to documentation and authorization denial reasons.
- Diagnosis Selection, Documentation, and Procedure Selection receive most failed-audit error-category probability.
- Passing audits use `financial_impact = 0`; failed-audit impact is right-skewed and capped.

These are tendencies for analytical testing, not fields in the raw data. The generated run measured Complex Claims at 12.824% audit failures versus roughly 6.5%–7.0% for the four valid comparison units. Northstar Medical Group measured 14.211% denials versus an 8.213% overall rate. Manual-review claims had a 13-day median processing time versus 4 days otherwise. Early-period audit failures measured 7.963% and later-period failures 6.853%. The three leading error categories represented 77.301% of failures.

The generation summary also records the measured winter-to-summer average volume ratio, Complex Claims mean billed amount relative to other units, and the share of denied claims with zero payment. These provide direct evidence for the remaining seasonal, cost, and denial-payment tendencies without introducing pattern labels into raw source rows.

## Controlled defects

The clean claims frame is referentially valid and financially consistent before injection. The dedicated injection step corrupts non-overlapping row selections and records each change in `data/reference/injected_quality_defects.csv`. Injected categories cover missing values, realistic duplicate-submission signatures with different claim IDs, invalid status and date order, financial violations, unknown references, and invalid code formats. The validated run contains 2,774 manifest rows, or 3.699% relative to claim count; no individual defect type dominates the dataset.

Missing provider/procedure and invalid-format injections use modest source-system weighting. `PARTNER_FEED` has the greatest selection weight and `LEGACY_ADJ` a smaller elevation, creating a discoverable source-quality tendency without guaranteeing that every run or small sample ranks identically.

The manifest is test ground truth, not a production source and not a future quality-issue table. Phase 5 must independently evaluate source/Silver data and compare detections to this ground truth.

## Limitations and assumptions

- The data does not represent a particular payer, contract, provider network, or population.
- ICD-10-CM-like and CPT/HCPCS-like values come from small plausible lists and are not complete, current, or authoritative code sets.
- Membership, adjudication, status transitions, audit selection, and financial relationships are simplified.
- Provider groups, coders, amounts, errors, and audits are synthetic.
- Dates may extend beyond 2025 for audit activity after a late-2025 claim, while claim service history remains within the defined period.
- The generator demonstrates analytical structure, not clinical decision support, payment accuracy, fraud detection, or production-scale performance.
