# EXP-022 — Support bounce and false breakdown, with the target at resistance (pre-registered 2026-12-17 17:50, user's S/R method)
1h bars from 1m. Pivots use only confirmed past data.

- **Pivots:**
  - swing low at j if l[j] = min(l[j-3 .. j+3]);
  - swing high at j if h[j] = max(h[j-3 .. j+3]);
  - a pivot is usable at bar i only if j + 3 ≤ i − 1 (already confirmed);
  - lookback 30 days (720 h).
- **Support S:** a swing low with ≥ K touches, a touch meaning other swing lows within ±1 % of it. Use the highest such S below the current close. **Resistance R:** the lowest swing high above the close.
- **Signal at the close of bar i, two types:**
  - **TOUCH:** l[i] ≤ S × 1.005, c[i] > S and c[i] > o[i] (a test of support, rejected, closing green).
  - **SPRING (false breakdown):** l[i] < S × 0.99 and c[i] > S (broke support, then reclaimed it in the same hour).
- **Room filter:** (R / c − 1) ≥ 2 × (1 − S × 0.985 / c).
- **Trade:**
  - stop = S × 0.985;
  - target = R × 0.995;
  - max hold 72 h;
  - stop distance clipped to 1.5–15 %.
- 24h qv ≥ 0.5 M; the pair eligible; cooldown 24 h per coin.
- **Grid (4):** type ∈ {TOUCH, SPRING} × K ∈ {2, 3}.
- **Splits:** dev 2023 (highest mean, n ≥ 100), then 2024/2025 unchanged, then the 2026 holdout. Costs and entry follow v1.
