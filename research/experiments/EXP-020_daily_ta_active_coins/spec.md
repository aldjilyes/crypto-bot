# EXP-020 — The user's daily plan (pre-registered 2026-12-17 17:30, before any run)
These are exactly the rules now printed in the morning report, tested on every year. The signal is at the UTC daily close, and entry follows v1 (2-minute delay, 1m fills, v1 costs).

- **Active coin:** at least 3 of the previous 30 daily candles have high/open − 1 ≥ 20 %. The pair must be eligible (v1 §A.8) and have daily qv ≥ 1 M.
- **R-A trend pullback:** close > EMA20 > EMA50 (daily), and close ≤ EMA20 × 1.03 (near the pullback zone).
- **R-B oversold bounce:** daily RSI14 < 30, and close > the previous close (a green day).
- **Exits (3):**
  - X1: stop = 1.5 × daily ATR14 %, target = 2 × stop, max 72 h;
  - X2: stop = 3 % below the 3-day low, target = the 30-day high, max 7 days (the morning-report levels);
  - X3: stop = 1.5 × daily ATR14 %, arm at +1 × stop → stop to entry, trail 1 × stop, max 7 days.
- Stops are clipped to 3–25 %. Cooldown: 3 days per coin per rule.
- **Years:** 2023, 2024, 2025, 2026, each reported separately. Pass = net mean > 0 in **every** year (criteria v1 gates are applied for the final verdict).
