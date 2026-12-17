# TEAMB-07_market_shock_rebound — RESULT

Spec: TEAMB-07 — Market-wide shock → high-beta overshoot rebound (BTC-shock reaction) (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (2023).** Only config with n>=100 (S=0.015) negative net (U1 −0.16 %, U2 −1.22 %); S=0.025 n=43 and negative.

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | S=0.015,U1 | 126 | 0.134 | -0.159 | 54.0 | 0.916 | [-0.873, 0.514] | 0.826 | -0.32 | 4.9317 (24, 31.2 %) | 25.4882 | 35.16 |
| 2023 | S=0.015,U2 | 126 | -0.92 | -1.217 | 36.5 | 0.6 | [-2.202, -0.165] | -2.533 | -1.94 | 4.689 (14, 36.3 %) | 7.986 | 27.46 |
| 2023 | S=0.025,U1 | 43 | -0.017 | -0.309 | 53.5 | 0.851 | [-1.601, 0.946] | 0.876 | -0.84 | 5.691 (42, 29.6 %) | 31.0767 | 35.94 |
| 2023 | S=0.025,U2 | 43 | -1.189 | -1.485 | 32.6 | 0.539 | [-3.14, 0.424] | -1.925 | -3.079 | 4.9573 (7, 32.1 %) | 18.0625 | 32.52 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
