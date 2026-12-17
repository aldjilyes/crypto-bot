# TEAMB-05_intraday_session_momentum — RESULT

Spec: TEAMB-05 — Intraday cross-sectional session momentum (time-of-day) (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (2023).** All 4 negative gross (−0.65 % to −1.36 %): session leaders mean-revert in the US session, the opposite of the hypothesis.

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | M=0.05,E=12 | 350 | -1.258 | -1.594 | 24.3 | 0.551 | [-2.312, -0.786] | -5.275 | -2.154 | 4.8973 (22, 42.8 %) | 4.7838 | 24.84 |
| 2023 | M=0.05,E=14 | 351 | -0.797 | -1.128 | 27.4 | 0.651 | [-1.864, -0.341] | -5.275 | -1.676 | 4.9032 (15, 33.3 %) | 4.8039 | 24.83 |
| 2023 | M=0.1,E=12 | 291 | -1.36 | -1.693 | 24.7 | 0.546 | [-2.51, -0.79] | -5.275 | -2.37 | 4.753 (13, 37.0 %) | 4.9551 | 24.97 |
| 2023 | M=0.1,E=14 | 293 | -0.652 | -0.978 | 27.0 | 0.709 | [-1.846, -0.019] | -5.275 | -1.634 | 4.9103 (13, 32.0 %) | 4.9014 | 24.97 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
