# TEAMB-08_strength_in_weak_market — RESULT

Spec: TEAMB-08 — Relative strength in a weak market (idiosyncratic news continuation) (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (2023).** All 4 strongly negative (gross −0.49 % to −2.14 %): coins strong in a weak market reverse rather than continue.

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | R=0.05,Q1 | 435 | -1.956 | -2.302 | 20.0 | 0.513 | [-3.153, -1.354] | -6.328 | -2.983 | 4.7594 (8, 32.0 %) | 4.7886 | 24.67 |
| 2023 | R=0.05,Q2 | 435 | -0.528 | -0.896 | 42.1 | 0.729 | [-1.583, -0.165] | -6.272 | -1.353 | 4.6972 (59, 45.7 %) | 4.8947 | 24.45 |
| 2023 | R=0.15,Q1 | 259 | -2.141 | -2.472 | 15.4 | 0.524 | [-3.722, -1.062] | -6.328 | -3.585 | 4.8663 (7, 30.5 %) | 4.8523 | 24.95 |
| 2023 | R=0.15,Q2 | 259 | -0.49 | -0.838 | 42.5 | 0.749 | [-1.727, 0.132] | -6.272 | -1.489 | 4.7207 (39, 39.2 %) | 4.7645 | 24.87 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
