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
| 20 | capitulation (coin 24h <= -10 %) into 4h/daily support, reclaim/confirm | 4 | reclaim_4h: 150, +1.186, +0.773 | yes | n470 net -0.521 PF0.83 FAIL | n875 net -0.615 PF0.78 FAIL | not run |
| 21 | Wyckoff spring of sideways 30-day range low (target mid/top, 72/168 h) | 4 | mid_72h... best top_72h: 421, -0.385, -0.985 | no | – | – | – |
| 22 | 4h support + daily-level confluence (low / low-or-high) | 4 | none > 0 (best reclaim_dany n367 net -0.177) | no | – | – | – |
| 23 | 1h support + daily-level confluence | 4 | none with n>=150 (max n 75) | no | – | – | – |
| 24 | false breakdown with low vs high sweep volume (4h) | 4 | none > 0 (best reclaim_lowvol n444 net -0.336) | no | – | – | – |
| 25 | 4h support in active coins (7d range >= 30/60 %) | 4 | reclaim_A30: 519, +0.598, +0.147 | yes | n1470 net -0.443 PF0.84 FAIL | n2024 net +0.038 PF1.01 FAIL | not run |
| 26 | 4h reclaim with ATR-widened stop / partial 1R exit | 4 | none > 0 (best atr0.5 n660 net -0.290) | no | – | – | – |
| 27 | signals 06–18 UTC only (4h touch/reclaim, daily reclaim/confirm) | 4 | 1d_confirm: 265, +2.160, +1.531 | yes | n404 net -0.172 PF0.95 FAIL | n547 net -2.369 PF0.43 FAIL | not run |
| 28 | 15-minute support levels (touch/spring, qv >= 2 M / 10 M) | 4 | none > 0 (best touch_q10M n400 net -0.260) | no | – | – | – |
| 29 | 4h level + 15m entry (reclaim/confirm, qv 0.5 M / 5 M) | 4 | none > 0 (best reclaim n1355 net -0.269) | no | – | – | – |
| 30 | volume-profile HVN supports (touch/reclaim ± BTC regime) | 4 | reclaim: 175, +1.248, +0.805 | yes | n296 net -1.285 PF0.58 FAIL | n182 net -0.46 PF0.82 FAIL | not run |
| 31 | weekly (major) support levels | 4 | reclaim: 179, -1.246, -1.850 | no | – | – | – |
| 32 | user rulebook combined (4h/daily, reclaim/confirm, room>=2R, r24<=5 %, BTC & coin uptrend, qv>=2 M) | 4 | none eligible: 4h negative; daily +2.3/+2.5 % net but n 78/63 < 150 | no | – | – | – |
| 33 | user rulebook, daily levels, reclaim OR confirm (dev-tuned from 32) | 2 | union_q0.5: 177, +2.598, +2.066 | yes | n198 net -1.659 PF0.57 FAIL | n216 net -1.923 PF0.47 FAIL | not run |

## Totals and verdict (2026-12-17)
* Scenarios: 33 (+1 dev-only diagnostic D1). Configurations tested on 2023: 32 × 4 + 2 = **130**.
* Advanced past dev (selected config net > 0, n >= 150): 12 (01, 03, 04, 05, 11, 13, 15, 20, 25, 27, 30, 33) -> 24 walk-forward runs.
* Passed 2024 AND 2025 (net > 0, PF >= 1.15, n >= 100, ex-top-5 > 0, top coin <= 25 %): **0**. Only one advanced config had a positive 2024 (01: +0.657 %, PF 1.28); it failed 2025.
* 2026 holdout: **never opened** (no candidate).
* Pattern: gross return per trade of support / false-breakdown / breakout-retest entries is ~0 across timeframes (15m, 1h, 4h, daily, weekly,
  volume-profile). Every 2023 "winner" was a 2023 regime effect (alt recovery) and reversed in 2024–2025; daily-level support buys were
  worst in 2025 (win 12–17 %). With ~0.3–0.6 % round-trip costs, net is negative.
* Reproducibility: TEAMC-02 reclaim_K0 2023 re-run with the final tc.py gives identical n / gross / net.
