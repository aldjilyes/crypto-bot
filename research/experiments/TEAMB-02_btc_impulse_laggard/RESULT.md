# TEAMB-02_btc_impulse_laggard — RESULT

Spec: TEAMB-02 — BTC impulse → high-beta laggard catch-up (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at walk-forward (2024, 2025).** Selected G=0.01,Y1 positive in 2023 (+0.28 % net, n=162) but driven by outliers (median −0.26 %, mean ex-top-5 −0.22 %, OGUSDT alone +41 % summed). 2024 −0.38 %, 2025 −0.79 % net; gross also negative in both.

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | G=0.01,Y1 | 162 | 0.578 | 0.283 | 46.3 | 1.261 | [-0.324, 1.001] | -0.262 | -0.22 | 4.9396 (83, 29.4 %) | 41.9382 | 40.27 |
| 2023 | G=0.01,Y2 | 162 | 0.579 | 0.277 | 39.5 | 1.16 | [-0.559, 1.2] | -0.93 | -0.397 | 4.8295 (83, 42.2 %) | 33.6269 | 40.17 |
| 2023 | G=0.02,Y1 | 29 | 1.394 | 1.098 | 48.3 | 1.912 | [-1.065, 4.447] | -0.113 | -1.007 | 8.4998 (26, 19.4 %) | 44.5726 | 39.3 |
| 2023 | G=0.02,Y2 | 29 | 1.431 | 1.128 | 55.2 | 1.714 | [-0.956, 3.64] | 0.756 | -1.029 | 8.8756 (24, 17.3 %) | 45.4864 | 39.59 |
| 2024 | G=0.01,Y1 | 301 | -0.085 | -0.376 | 39.5 | 0.713 | [-0.714, -0.025] | -0.51 | -0.567 | 4.8315 (104, 37.0 %) | 12.5282 | 29.36 |
| 2025 | G=0.01,Y1 | 172 | -0.497 | -0.791 | 36.6 | 0.511 | [-1.214, -0.366] | -0.833 | -1.0 | 4.9336 (38, 31.5 %) | 10.7064 | 28.2 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
