# Performance

The current system is optimized for research integrity and low-volume collection.

- SQLite is sufficient for local experiments with thousands to low millions of observations.
- Money is stored as integer cents to avoid floating-point drift.
- Analysis loads observations into memory because research reports are expected to be scoped by experiment or project. If experiments grow beyond local memory, add date or subject filters before adding a new database layer.
- Evidence files are stored outside SQLite. The database stores paths and SHA-256 hashes so screenshots or HTML snapshots do not bloat query performance.
- `next-runs` randomizes in memory. That is acceptable because the number of active subjects and scenarios should remain intentionally small for low-impact collection.
- `run-sweeps` is CPU-light Monte Carlo simulation. Twenty thousand iterations across the built-in levers completes quickly on a laptop and is deterministic with a fixed seed.

Collection should remain rate-limited and respectful. Large-scale crawling is outside this system's design goals.
