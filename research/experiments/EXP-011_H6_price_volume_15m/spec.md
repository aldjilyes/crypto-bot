# EXP-011 — H6 Price-volume confirmation, 15m, liquid coins only (pre-registered 2026-12-17 01:15, before any run)
Criteria v1. 15m bars built from 5m (aligned).

- **Signal at the close of 15m bar i:**
  - c[i] > max high of bars i-16 .. i-1 (4h);
  - body (c−o) ≥ 60 % of the range (h−l), with c > o;
  - qv[i] ≥ K × mean qv of bars i-96 .. i-1 (24h);
  - taker-buy share ≥ 0.60;
  - 24h qv ≥ **5 M USDT** (liquid coins only, for lower costs);
  - bar return ≤ 6 %.
  - Cooldown 4 h per coin.
- **Grid (4 configurations):**
  - K ∈ {3, 6}
  - Exit ∈ {
    - E7: stop 2.5 %, target 5 %, max 6 h;
    - E8: stop 3 %, arm +3 % → entry, trail 2 %, max 6 h }
- **Selection:** highest 2023 mean, n ≥ 100. Then 2024 and 2025 are run only if 2023 > 0.
