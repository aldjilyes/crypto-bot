# TEAMB-04_listing_age_breakout — RESULT

Spec: TEAMB-04 — Post-listing first reclaim (listing-age effect) (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at dev (2023).** n<100 (97/62) and all configs negative gross; post-listing reclaims fail (new listings keep bleeding).

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | DD=0.3,W1 | 97 | -1.782 | -2.152 | 25.8 | 0.525 | [-3.489, -0.665] | -6.328 | -2.904 | 4.7269 (6, 32.5 %) | 6.8088 | 24.98 |
| 2023 | DD=0.3,W2 | 97 | -0.167 | -0.562 | 40.2 | 0.843 | [-2.264, 1.416] | -6.272 | -2.127 | 4.8068 (11, 31.3 %) | 10.092 | 32.57 |
| 2023 | DD=0.5,W1 | 62 | -1.876 | -2.246 | 24.2 | 0.514 | [-3.97, -0.403] | -6.3 | -3.467 | 4.8433 (9, 30.8 %) | 10.3335 | 27.27 |
| 2023 | DD=0.5,W2 | 62 | -0.711 | -1.101 | 32.3 | 0.735 | [-3.279, 1.511] | -6.272 | -3.176 | 4.6927 (9, 33.0 %) | 13.9178 | 31.91 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
