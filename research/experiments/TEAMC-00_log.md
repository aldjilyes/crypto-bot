# Team C — running log (support/resistance family, Binance spot long-only)

Started 2026-12-17. Protocol: spec.md written before each run; dev = 2023 only; selection rule (every scenario):
among the scenario's configs with n >= 150 on 2023, pick the highest mean net per trade; it advances only if that mean > 0.
Advanced config runs unchanged on 2024 and 2025: candidate = net mean > 0, PF >= 1.15, n >= 100 in each year, mean ex-top-5 > 0,
no coin > 25 % of net. Only then freeze + 2026 holdout once (net > 0, PF >= 1.10).
Common code: TEAMC-00_common/tc.py (level engine) + frozen engine sim.py (fills, costs, accounts). Data panel: /home/claude/teamc_cache
(hourly UTC panel, copied from the Team B data-prep panel built from SYM_5m.npz).
Prior: EXP-022 (1h pivots, TOUCH/SPRING, target = resistance) gross ~0, net -0.45..-0.54 % on 2023.

## Scenario / config count
| # | scenario | configs on 2023 | 2023 selected (n, gross, net) | advanced? | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| 01 | fresh 1h level, touch/spring × K | 4 | spring_K0: 306, +0.467, +0.097 | yes (marginal) | n882 net +0.657 PF1.28 | n784 net -0.405 PF0.84 FAIL | not run |
| 02 | 4h levels, touch/reclaim × K | 4 | reclaim_K0: 1045, +0.148, -0.358 | no | – | – | – |
| 03 | daily levels + 1h entry (touch/spring/reclaim/confirm) | 4 | confirm: 612, +1.139, +0.516 | yes | n929 net -0.78 PF0.78 FAIL | n1377 net -1.77 PF0.53 FAIL | not run |
| D1 | dev-only diagnostic of 2023 feature buckets (pools of 02 reclaim_K0 and 03 reclaim); no selection | 0 (diagnostic; ~13 features × 2 pools inspected) | – | – | – | – | – |
| 04 | daily levels + 1h entry, BTC>30d SMA (± coin trend) | 4 | confirm_btc: 201, +3.002, +2.437 | yes | n345 net -0.388 PF0.89 FAIL | n403 net -2.061 PF0.47 FAIL | not run |
| 05 | 4h reclaim, BTC>30d SMA (± vol cap, ± liquidity band) | 4 | btc_liq: 381, +0.659, +0.252 | yes | n772 net -0.688 PF0.74 FAIL | n615 net +0.02 PF1.01 FAIL | not run |
| 06 | 4h resistance breakout + retest holds (± breakout volume) | 4 | retest_v2: 7991, +0.010, -0.496 | no | – | – | – |
| 07 | buy daily-resistance breakout close (± volume, ± no +5 % in 24 h) | 4 | bo_v2_q5: 555, -0.118, -0.706 | no | – | – | – |
| 08 | daily breakout + retest holds, 3R vs trailing exits | 4 | retest_3R: 3013, -0.142, -0.610 | no | – | – | – |
| 09 | range trading on 4h (resistance tested twice, width 6–25 %) | 4 | none with n>=150 & net>0 (touch_K0 n113 net 0.00) | no | – | – | – |
| 10 | daily support, qv24 >= 20 M | 4 | none with n>=150 (max n 102) | no | – | – | – |
| 11 | daily reclaim, exit variants (1.5R, 2R, trail, resistance 336 h) | 4 | res336: 970, +0.769, +0.164 | yes | n2041 net -1.221 PF0.65 FAIL | n2870 net -1.569 PF0.56 FAIL | not run |
| 12 | 4h levels, qv24 >= 50 M only | 4 | none with n>=150 (max n 101, net -0.404) | no | – | – | – |
| 13 | daily strong levels (role reversal RR>=1 / K>=1) | 4 | reclaim_K1: 200, +0.789, +0.150 | yes | n390 net -0.713 PF0.76 FAIL | n516 net -1.526 PF0.54 FAIL | not run |
| 14 | round-number supports (4h / 1h levels) | 4 | none with n>=150 (max n 58) | no | – | – | – |
| 15 | support test after BTC 72h <= -3 % (4h/daily, reclaim/confirm) | 4 | 1d_confirm: 155, +1.344, +0.718 | yes | n469 net -0.633 PF0.82 FAIL | n484 net -2.066 PF0.51 FAIL | not run |
| 16 | pullback to 4h support in coin uptrend (>20d SMA, >50d SMA +10/20 %) | 4 | none > 0 (best touch_X10 n142 net -0.184) | no | – | – | – |
| 17 | shallow pullback to 1h support near 7d high, coin > 20d SMA | 4 | none with n>=150 (spring_Y15 n62 net +0.666) | no | – | – | – |
| 18 | 4h breakout+retest with coin > 50d SMA (± BTC regime) | 4 | retest_btc: 6760, -0.080, -0.587 | no | – | – | – |
| 19 | relative strength at 4h/daily support while BTC 24h <= -1.5 % | 4 | none with n>=150 (max n 59) | no | – | – | – |
