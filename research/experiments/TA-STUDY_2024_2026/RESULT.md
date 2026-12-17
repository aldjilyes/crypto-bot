# TA study (user-directed, 2026-12-17): classic indicators, all coins, every hour
- **Code:** `research/engine/ta_study.py`, `ta_analyze.py`, `ta_validate.py`.
- **Label:** from the next 5m open, does price reach +5 % before −3 % within 24 h? Ties count as a stop.
- **Break-even:** about a 44 % hit rate after about 0.5 % round-trip costs.
- **Development year:** 2026, at the user's choice. 2025 and 2024 are out of sample.

| Year | Hourly samples (coins, 24h qv ≥ 0.5 M) | Base hit rate | Coin-days with a ≥ +5 % move inside 24 h | Per day |
|---|---|---|---|---|
| 2026 (Jan–Nov) | 2,089,665 | 22.8 % | 56,215 | 168 coins |
| 2025 | 3,089,129 | 23.8 % | 85,517 | 234 coins |
| 2024 | 3,121,474 | 24.8 % | 86,929 | 237 coins |

**Indicator deciles (2026):**
- The best single predictor is ATR %, at a 35 % hit rate in its top decile.
- RSI, MACD histogram, EMA distance, Bollinger %B/width and the 1–72 h returns reach at most 30–34 %, always at the extremes (they measure volatility, not direction).

**Frozen rule R1:** ATR % > 2.3 % and BTC 24h ≤ −6.8 %. This is the only depth-3 tree leaf above break-even.

| Year | Hit rate (all signals) | Days | First signal per day |
|---|---|---|---|
| 2026 | 53.5 % | 14 | 50 % |
| 2025 | 40.5 % | 12 | 33 % |
| 2024 | 47.6 % | 14 | 43 % |

**Verdict on R1: rejected.**

**Gradient boosting** (21 features, trained on 2026), hit rate of the top-scored 0.1 / 1 / 5 %:
- 2026, in-sample: 98 / 82 / 56 %.
- **2025: 29 / 34 / 36 %.**
- **2024: 30 / 32 / 35 %.**
- First signal per day in 2024/2025: 24–43 %.

**Verdict: overfit. Out of sample, it is below break-even in every slice.**

**Conclusion:** opportunities of +5 % are abundant (170–240 coins a day), but classic indicators cannot select them ahead of time with enough accuracy to beat a −3 % stop after costs.
