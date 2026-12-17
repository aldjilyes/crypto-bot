# EXP-026 — The user's morning method with an altcoin-breadth regime (pre-registered 2026-12-17 22:45, before any run)
**The user's method (2024):** analyse in the morning; buy coins already rising mid-move; pumps then often ran for days with pullbacks.
**New ingredient:** an altcoin-breadth regime, which replaces BTC (EXP-025 showed BTC > MA50 does not protect altcoins).

- **Breadth (known at 00:00 UTC of day d):** the share of eligible coins with daily qv ≥ 1 M whose day d−1 close is above their own 20-day mean close.
  - Regime ON when breadth ≥ 50 %.
- **Morning signal:** every day at 07:00 UTC (08:00 Algiers), any coin with:
  - 24h return (close of 06:00 bar ÷ close 24 h earlier) between +10 % and +40 %;
  - close within 10 % of its 24h high;
  - 24h qv ≥ 1 M; pair eligible.
  - At most 1 signal per coin per day.
- **Entry:** v1 (07:00 + 2 min). Costs: v1.
- **Configurations (4):** regime ∈ {OFF (all days), ON only} × exit ∈ {
  - S: stop 6 %, target 12 %, max 48 h;
  - T: stop 6 %, arm +6 % → stop to entry, trail 8 %, max 5 days }
- **Splits:** dev 2023 (highest mean, n ≥ 100), validation 2024 and 2025 unchanged, holdout 2026 once. Breadth level by year is reported.
