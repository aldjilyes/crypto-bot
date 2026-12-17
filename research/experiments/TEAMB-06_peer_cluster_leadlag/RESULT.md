# TEAMB-06_peer_cluster_leadlag — RESULT

Spec: TEAMB-06 — Peer-cluster lead-lag / sector rotation (pre-registered) (see spec.md, pre-registered before any run).
**Verdict: REJECTED at walk-forward (2025).** Selected P=0.02,V1: 2023 +0.29 % net (n=154), 2024 +0.05 % (n=600, PF 1.03, CI spans 0), 2025 −0.56 % (n=479, CI below 0). 2023 result outlier-driven (median −0.59 %, ex-top-5 −0.67 %).

Configurations tested: 4 on 2023; only the selected one on later years. 2026 holdout NOT opened (no candidate passed 2023–2025).

| year | config | n | gross mean % | net mean % | win % | PF | net CI95 % | median % | mean ex-top5 % | acct 7 end (trades, maxDD) | acct 37 end (1 pos) | acct 37 (5 slots) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | P=0.02,V1 | 154 | 0.62 | 0.287 | 35.1 | 1.218 | [-0.701, 1.671] | -0.587 | -0.672 | 4.854 (80, 34.4 %) | 21.4852 | 39.01 |
| 2023 | P=0.02,V2 | 154 | 0.137 | -0.221 | 50.0 | 0.849 | [-0.794, 0.388] | 0.03 | -0.6 | 4.8645 (121, 40.0 %) | 25.0986 | 34.5 |
| 2023 | P=0.04,V1 | 48 | 2.394 | 2.061 | 52.1 | 2.827 | [-0.44, 6.051] | 0.123 | -0.534 | 7.7289 (44, 17.8 %) | 41.04 | 44.22 |
| 2023 | P=0.04,V2 | 48 | 0.816 | 0.455 | 66.7 | 1.457 | [-0.418, 1.321] | 0.74 | -0.081 | 8.9701 (47, 13.7 %) | 47.5186 | 38.57 |
| 2024 | P=0.02,V1 | 600 | 0.362 | 0.045 | 45.0 | 1.032 | [-0.313, 0.419] | -0.451 | -0.212 | 7.1932 (437, 62.3 %) | 37.2385 | 38.14 |
| 2025 | P=0.02,V1 | 479 | -0.229 | -0.556 | 41.1 | 0.651 | [-0.849, -0.259] | -0.704 | -0.689 | 4.949 (52, 34.3 %) | 4.9821 | 24.95 |

Account note: the 7 USDT account stops trading once the balance falls below the 5 USDT minimum notional, so an end value ~4.7–4.9 means it was effectively wiped out.
Files: results/{year}.json (full metrics incl. monthly, exit reasons, top coins, skipped trades), results/trades_{year}.csv.gz, results/summary_{year}.txt. Code: run.py + ../TEAMB-00_common/tb.py.
