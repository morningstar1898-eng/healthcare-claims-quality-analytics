# Data Boundary

This directory contains synthetic local-development data only. `raw/` holds regenerated source extracts, `reference/` holds the defect ground truth and measured generation summary, and `sample/` holds small review-safe examples with the same source schemas.

Full raw CSVs are ignored by Git because `python -m src.generation.generate_all` recreates them deterministically from configuration and seed. The reference manifest, metrics summary, and samples are committed. Never place PHI, real patient records, production extracts, or credentials here.
