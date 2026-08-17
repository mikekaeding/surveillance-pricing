# Architecture

The lab is structured around auditable observations rather than hidden collection tricks.

## Data Flow

1. A plan file defines subjects and scenarios.
2. `load-plan` upserts subjects and scenarios into SQLite.
3. `next-runs` creates a randomized collection order from active subject/scenario pairs.
4. Researchers or authorized collectors record observations.
5. The repository hashes local evidence files and stores normalized money fields as cents.
6. `analyze` reads observations, compares matched scenario pairs where possible, compares broader scenario-axis values within each subject, and writes a Markdown report.

## Core Concepts

- **Subject**: The thing being priced, such as a hotel room, grocery basket, restaurant basket, or retail item.
- **Scenario**: The legitimate user-visible path used to request a price, such as direct desktop logged-out, loyalty mobile, pickup, delivery, ZIP code, or booking channel.
- **Observation**: One measured price with timestamp, source URL, optional evidence path, evidence SHA-256, and structured metadata.
- **Evidence**: A screenshot, HTML snapshot, receipt preview, or other local file that can support later audit.
- **Controlled Principle Finding**: A repeated advantage from matched scenario pairs where every axis except the tested axis is held constant.
- **Observational Principle Finding**: A repeated within-subject price advantage for one scenario axis, reported with co-varied axes that may be confounding the result.

## Module Boundaries

- `cli.py` owns argument parsing and user-facing command behavior.
- `database.py` owns SQLite schema migrations and persistence.
- `models.py` owns typed data structures shared across modules.
- `plans.py` owns JSON plan validation and built-in templates.
- `analysis.py` owns report-ready summaries, controlled principle detection, observational principle detection, and fee-inversion detection.
- `demo.py` owns deterministic synthetic observations used to test reporting behavior without touching live services.
- `money.py` owns parsing and formatting decimal currency values.
- `evidence.py` owns local evidence hashing.

This boundary keeps collection, storage, and analysis independent. Future collectors can write observations through the same repository API without changing reporting.
