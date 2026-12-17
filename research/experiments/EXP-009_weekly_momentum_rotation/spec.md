# EXP-009 — Weekly cross-sectional momentum rotation (pre-registered 2026-12-17 01:10, before any run)
Criteria v1.1.

- **Rebalance:** every Monday 00:00 UTC.
- **Eligible coins:** pairs eligible under v1 §A.8, with mean daily qv over the last 30 days ≥ 2 M USDT and at least 35 days of history.
- **Ranking:** return over the 28 days ending at the Sunday close.
- **Holdings:** buy the top N at the Monday open, sell at the next Monday open. Round-trip costs are charged every week, even if the coin stays in the top N (conservative). If a coin stops trading during the week, it is sold at its last close.
- **Configurations (4):**
  - N ∈ {1, 3}
  - regime ∈ {off, on}. "On" means: hold cash for the week if BTC's Sunday close ≤ its 50-day mean.
- **Accounts:** N = 1 is run with 7 USDT and 37 USDT. N = 3 is run with 37 USDT only (7 USDT cannot fund 3 × 5 USDT).
- **Baseline:** 1,000 random selections of N eligible coins per week, held on the same weeks.
- **Neighbours:** lookback 21 / 42 days; N = 2.
