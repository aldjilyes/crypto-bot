# Team C — running log (support/resistance family, Binance spot long-only)

Started 2026-12-17. Protocol: spec.md written before each run; dev = 2023 only; selection rule (every scenario):
among the scenario's configs with n >= 150 on 2023, pick the highest mean net per trade; it advances only if that mean > 0.
Advanced config runs unchanged on 2024 and 2025: candidate = net mean > 0, PF >= 1.15, n >= 100 in each year, mean ex-top-5 > 0,
no coin > 25 % of net. Only then freeze + 2026 holdout once (net > 0, PF >= 1.10).
Common code: TEAMC-00_common/tc.py (level engine) + frozen engine sim.py (fills, costs, accounts). Data panel: /home/claude/teamc_cache
(hourly UTC panel, copied from the Team B data-prep panel built from SYM_5m.npz).
Prior: EXP-022 (1h pivots, TOUCH/SPRING, target = resistance) gross ~0, net -0.45..-0.54 % on 2023.

## Scenario / config count
| # | scenario | configs on 2023 | 2023 selected (n, gross, net) | advanced? | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
