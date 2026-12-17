# TEAMB-03_takerflow_flip — RESULT

Spec: TEAMB-03 — Taker-flow flip after a sell-off (order-flow exhaustion) (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (count).** No config reaches n>=100 in 2023 (47 and 6 signals). Small samples positive but not testable under the rules.

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | D=0.06,Z1 | 47 | 0.779 | 0.386 | 53.2 | 1.307 | [-0.613, 1.387] | 0.824 | -0.113 | 8.4828 (37, 16.6 %) | 45.9082 | 38.1 |
| 2023 | D=0.06,Z2 | 47 | 0.543 | 0.086 | 61.7 | 1.059 | [-1.019, 1.219] | 0.579 | -0.751 | 7.3337 (37, 18.8 %) | 40.9597 | 36.87 |
| 2023 | D=0.12,Z1 | 6 | 3.454 | 2.989 | 83.3 | 36.418 | [1.293, 4.529] | 4.424 | -0.506 | 8.0283 (4, 0 %) | 42.492 | 38.34 |
| 2023 | D=0.12,Z2 | 6 | 2.948 | 2.356 | 100.0 | 141349871832.721 | [1.076, 3.574] | 2.791 | 0.143 | 7.739 (4, 0 %) | 40.9194 | 38.05 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
