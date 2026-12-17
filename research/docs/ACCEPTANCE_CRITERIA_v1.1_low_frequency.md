# Acceptance criteria v1.1 — low-frequency (swing / trend) systems
Registered on 2026-12-17 01:10, **before** any swing or trend experiment was run. It applies to EXP-008 and later low-frequency experiments only. v1 is unchanged for intraday systems.

Everything in v1 applies (execution, costs, splits, gates C1, C2, C4–C11), **except:**
- **C3 (frequency):** at least 20 trades per year in each of 2024 and 2025, instead of 100.
- **C4 (baseline):** beat the 95th percentile of ≥ 1,000 matched random selections (the same rebalance or entry dates, the same number of positions, the same eligible pool). **Also** report the result against BTC buy-and-hold over the same year; that comparison is information only.
- **Decision order:** results for 2023, 2024 and 2025 are all computed and published. A system passes only if it meets the gates in 2023 (dev) **and** in 2024 and 2025 (validation).
- **Daily-bar execution:**
  - Entry at the next day's open (00:00 UTC; manual execution in the first minutes is assumed).
  - The hard stop is checked on daily lows, with fill = min(stop, that day's open).
  - The trend exit is taken at the next day's open.
- **Costs:** the v1 tiers per side, using the coin's 24h quote volume at entry. Stops pay double slippage.
