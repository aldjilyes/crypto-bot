# TEAMB-01_xs_residual_reversal — RESULT

Spec: TEAMB-01 — Cross-sectional 24 h residual reversal (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (2023).** All 4 configs negative gross and net; the 24 h idiosyncratic loser keeps falling (no reversal at 1-day horizon for qv24>=5M coins).

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | T=0.1,X1 | 965 | -0.608 | -0.941 | 40.8 | 0.684 | [-1.279, -0.607] | -2.445 | -0.976 | 4.6977 (29, 43.6 %) | 4.8743 | 24.99 |
| 2023 | T=0.1,X2 | 965 | -0.618 | -0.953 | 30.8 | 0.722 | [-1.474, -0.411] | -3.615 | -1.253 | 4.6819 (17, 42.5 %) | 4.6942 | 24.75 |
| 2023 | T=0.2,X1 | 178 | -0.769 | -1.086 | 42.7 | 0.678 | [-1.92, -0.255] | -5.728 | -1.283 | 4.9335 (10, 29.5 %) | 4.7495 | 26.41 |
| 2023 | T=0.2,X2 | 178 | -2.133 | -2.452 | 20.8 | 0.445 | [-3.622, -1.111] | -6.272 | -3.611 | 4.9816 (8, 28.8 %) | 4.6977 | 24.55 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
