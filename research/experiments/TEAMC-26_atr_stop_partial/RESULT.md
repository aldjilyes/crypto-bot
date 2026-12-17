# TEAMC-26_atr_stop_partial — RESULT

**Verdict: REJECTED at dev (2023).** ATR-widened stops and partial 1R exits: all negative net (-0.29..-0.49 %). (avg target column for part* shows only the 1R leg.)

| year | config | n | gross % | net % | win % | PF | avg stop % | avg target % | mean ex-top5 % | top coin share of net | acct 7 end | acct 37 end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | atr0.5 | 660 | 0.209 | -0.29 | 32.0 | 0.898 | 3.88 | 12.72 | -0.497 | None | 4.8222 (89 tr) | 19.3543 |
| 2023 | atr1.0 | 389 | 0.178 | -0.313 | 33.9 | 0.902 | 4.83 | 14.77 | -0.643 | None | 4.8399 (85 tr) | 22.0905 |
| 2023 | part1R | 1045 | 0.013 | -0.483 | 30.0 | 0.741 | 2.92 | 2.92 | -0.578 | None | 5.0018 (87 tr) | 11.6722 |
| 2023 | atr0.5_part1R | 660 | 0.006 | -0.486 | 35.5 | 0.792 | 3.88 | 3.88 | -0.614 | None | 4.9931 (78 tr) | 16.2929 |

Account columns: sim.account, one position, whole balance, start 7 / 37 USDT. An end of ~4.7–5 means the balance fell below the 5 USDT min notional and trading stopped.
