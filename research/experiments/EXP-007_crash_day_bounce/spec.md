# EXP-007 — Crash-day bounce on 1m data with delisted coins (pre-registered 2026-12-17 00:40, before any run)
The rule was found earlier on 2024–2025 hourly data (survivor universe). **2023 was never used for it, so 2023 is a true out-of-sample test.** 2024/2025 are re-run with 1m exits and the full universe, including delisted coins.

- **Coin condition at the close of hour i:**
  - r72 = c[i]/c[i-72] − 1 ≤ −30 %;
  - c[i] / min(l[i-71 .. i]) − 1 ≥ 8 %;
  - c[i] > o[i];
  - 24h qv ≥ 0.5 M USDT.
- **Market condition:** at hour i, the number of eligible coins with r72 ≤ −30 % is ≥ 10.
- Cooldown 24 h per coin.
- **Exits (2, fixed):**
  - E5: stop 8 %, max 24 h (time exit);
  - E6: stop 8 %, arm +5 % → entry, trail 3 %, max 24 h.
- **Ranking:** most liquid first (24h qv).
- **Gates:** criteria v1 §C, except gate 3 (≥ 100 trades/yr), which this rule cannot meet by design (it is an event rule). It is reported as a known failure of that gate, not waived silently.
