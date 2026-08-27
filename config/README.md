# Configuration

`project_config.example.yaml` defines version-safe defaults and documents the planned configuration contract. Copy it to an environment-specific file when implementation begins; do not add credentials to YAML or commit local secret-bearing files.

Paths, data volumes, random seeds, rule thresholds, and similar values should be externalized from business logic. Environment authentication should use environment variables for local development and a managed secret or identity mechanism in enterprise environments. Configuration will be validated at application boundaries in the phase that introduces executable code.
