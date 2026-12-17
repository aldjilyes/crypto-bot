# EXP-021 — Deep dip, then reclaim of the hourly EMA20 (pre-registered 2026-12-17 18:20; found by the pair search, frozen before any 2023 run)
**Origin:** `pair_search` tested 39,325 indicator-pair cells on 2024–2026. None reached ≥ 46 % in all three years. The best cell, at a 38 % floor, was:
- close between +0.194 % and +0.632 % above the 1h EMA20, **and**
- more than 4.379 % below the 1h EMA50.

Its hit rate for +5 % before −3 % was 51.8 / 48.2 / 44.9 % (2024 / 2025 / 2026), with n 1,987 / 1,537 / 619. The thresholds are the 2026 decile edges.

**2023 was never used in that search, so 2023 is a clean out-of-sample test.** Years 2024–2026 are in-sample for the selection.

**Rule (one fixed configuration):**
- **Signal at the close of 1h bar i:**
  - 0.00194 ≤ c/EMA20 − 1 < 0.00632, with EMA20 and EMA50 computed on 1h closes;
  - c/EMA50 − 1 < −0.04379;
  - 24h qv ≥ 0.5 M USDT; the pair eligible (v1 §A.8).
  - Cooldown 12 h per coin.
- **Entry:** v1 (2-minute delay, 1m fills). Costs: v1.
- **Exit:** target +5 %, stop −3 %, max 24 h. A second exit E9 (stop 5 %, target 10 %, 24 h) is reported for information.
- **Pass:** 2023 net mean > 0 with PF ≥ 1.1 and n ≥ 100. The 7 USDT account (first signal at a time) is reported.
