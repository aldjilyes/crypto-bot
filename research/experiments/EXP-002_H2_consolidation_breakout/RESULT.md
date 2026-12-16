# Result — dev year 2023: FAILED AT DEV (not run on 2024/2025, per spec)
Every pre-registered configuration has a negative mean net return per trade in 2023 (see `results/2023.json`; trade log in `results/trades_2023.csv.gz`).

**Diagnosis**, from the trade log:
- The **gross** mean (exit/entry − 1, before any cost) is between −0.18 % and +0.22 % per trade.
- Round-trip costs under the frozen model are about 0.50–0.67 %: 0.20 % fees plus spread and slippage of 0.13–0.18 % per side, doubled on stops.
- So the entries have, at best, a tiny gross edge that costs erase several times over.

The 7 USDT account falls below the 5 USDT minimum notional in every configuration.

**Status: REJECTED** (criterion C.1 failed on the development year).
