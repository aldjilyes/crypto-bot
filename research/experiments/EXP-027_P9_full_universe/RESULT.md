# EXP-027 — P9 "dip off the low" (frozen rule, unchanged) on full universe, 1m execution, cost v2
Date 2026-12-28. Script research/engine/p9_test.py. 707 pairs incl. delisted, 2-min delay, TP +5% / SL -4% / 24h, stop fill min(SL,open), double slip on stops.
Live paper 13-28 Dec 2026 (replayed on 1m): 13 trades, 8 TP, 4 SL, 1 time; +20.5% compounded.

| year | signals | mean/trade | 95% CI | random baseline | 7 USDT account (1 slot) |
|---|---|---|---|---|---|
| 2023 (unseen by fit) | 534 | +0.11% | [-0.24,+0.45] | -0.38% | 4.85 (below min notional) |
| 2024 | 3435 | +0.22% | [+0.08,+0.35] | -0.55% | 4.89 |
| 2025 | 3071 | -0.05% | [-0.20,+0.09] | -0.72% | 4.88 |
| 2026 | 2043 | -0.40% | [-0.58,-0.24] | -0.77% | 4.99 |

Finding: signal beats random entry by +0.4..+0.8%/trade every year (real selection edge), but net expectancy ~0 after costs; account fails. REJECTED.
Variant (declared before viewing): only when BTC 72h return > 0 -> 2023 +0.18, 2024 -0.13, 2025 -0.95, 2026 -0.77. Worse. REJECTED.
Live +20% over 13 trades is consistent with noise (historical win 43-52%, 8/13 = 62%).
