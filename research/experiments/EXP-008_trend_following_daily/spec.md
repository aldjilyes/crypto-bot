# EXP-008 — Daily trend following, Donchian 20/10 (pre-registered 2026-12-17 01:10, before any run)
Criteria v1.1. Daily bars (UTC) built from the 1m data. Universe as v1 §A.8.

- **Entry signal at day close d:**
  - c[d] > max high of days d-20 .. d-1;
  - mean daily qv over d-20 .. d-1 ≥ 1 M USDT;
  - the coin is not already held.
- **Entry:** open of day d+1.
- **Exit:** a close below the min low of the previous 10 days → sell at the next day's open. Hard stop 20 % below entry. Maximum hold 120 days.
- **Configurations (2):**
  - A: no regime filter;
  - B: enter only if BTC's close at d > BTC's 50-day mean close.
- **Accounts:**
  - 7 USDT, one position, taking the signal with the highest 20-day return when several arrive;
  - 37 USDT, up to 5 positions.
- **Neighbours:** 15/7 and 30/15 Donchian lengths.
