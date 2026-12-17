# EXP-010 — Trend filter on majors only (pre-registered 2026-12-17 01:25, before any run)
Motivation: EXP-008/009 show that long-only altcoin trend and momentum lose in 2024–2025, while BTC itself rose (2023 +156 %, 2024 +121 %, 2025 −6 %). This tests whether a simple trend filter on the most liquid coins keeps the uptrends and avoids the downtrends.

- **Coins:** BTCUSDT and ETHUSDT, each run separately with the whole account.
- **Rules (2):**
  - MA50: be long while the daily close > the 50-day mean close. Act at the next day's open.
  - DC20/10: enter on a close > the 20-day high; exit on a close < the 10-day low. Act at the next day's open.
- **Costs:** v1 tiers (both coins are ≥ 50 M → 0.03 %/side) plus 0.1 % fee per side.
- **Report:** trades, mean per trade, compounded return per year, max drawdown, against buy-and-hold.
- **Known gate failure:** fewer than 20 trades a year is likely. This is an allocation rule, not a trading rule, and is reported as such.
