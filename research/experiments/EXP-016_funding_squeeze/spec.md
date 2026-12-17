# EXP-016 — Spot entry when futures shorts are crowded (pre-registered 2026-12-17 15:45, before any run)
**New information source:** Binance USD-M perpetual funding rates (data.binance.vision fundingRate archives). 461 spot USDT pairs have a same-name perpetual.

**Idea:** very negative funding means many leveraged shorts. A squeeze, with shorts forced to buy back, can lift the price quickly. We only **buy spot**; futures are used as information only.

- **Signal at funding time t** (the minute of `calc_time`):
  - last_funding_rate ≤ F;
  - spot pair eligible (v1 §A.8);
  - spot 24h qv ≥ 1 M USDT (5m bars before t).
  - Cooldown 24 h per coin.
- **Entry:** v1 (2-minute delay after t). Costs: v1.
- **Grid (4 configurations):**
  - F ∈ {−0.10 %, −0.30 %} per funding interval
  - Exit ∈ {
    - E9: stop 5 %, target 10 %, max 24 h;
    - E1: stop 4 %, target 6 %, max 12 h }
- **Selection:** highest 2023 mean, n ≥ 100. 2024/2025 run only if 2023 > 0. The 2026 holdout only after passing.

**2023 dev result:** all 4 configurations are positive. Selected by the pre-registered rule (highest mean with n >= 100): F = -0.30 %, E9 (+0.35 %, n 362). It is run unchanged on 2024 and 2025 as `EXP-016-SEL`.
