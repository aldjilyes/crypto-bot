# EXP-023 — Classic open-source Freqtrade strategies, re-implemented (pre-registered 2026-12-17 19:00)
**Source:** github.com/freqtrade/freqtrade-strategies (cloned 2026-12-17). Running their code directly was blocked in this session, so the entry and exit rules were **re-implemented by hand from the source** with the authors' default/hyperopted parameters. We do **not** tune anything, so every year 2023–2026 is out of sample for us.

| Strategy | TF | Entry | Exit |
|---|---|---|---|
| ClucMay72018 | 5m | close < EMA50 (named ema100 in source) and close < 0.985 × BB(typical price, 20, 2) lower, and volume < 20 × mean volume of the previous 30 bars | ROI 1 %, stop −5 %, exit signal close > BB mid |
| BinHV45 | 1m | BB(close, 40, 2) with bbdelta > 0.7 % of close, closedelta > 1.7 % of close, tail < 2.5 % of bbdelta, close < previous lower band, close ≤ previous close | ROI 1.25 %, stop −5 % |
| Strategy002 | 5m | RSI < 30, slow stoch K < 20, close < BB lower, and a TA-Lib hammer | ROI 5 % (0–20 min), 4 % (20–30), 3 % (30–60), 1 % (60+); stop −10 %; exit signal SAR > close and fisher-RSI > 0.3 |
| hlhb | 4h | RSI(10) crosses above 50, EMA5 crosses above EMA10, and ADX > 25 | ROI 62 % (0–703 min), 21.9 % (703–2849), 3.6 % (2849–5520), 0 % (5520+); stop −32.1 %; trailing +1.17 % once +1.86 % is reached; exit on the opposite crosses with ADX > 25 |

**Execution:**
- Entry at the next bar's open (Freqtrade convention); 1m for BinHV45.
- Stop fills at min(stop, open), stop first within a bar.
- ROI and target fill at the level when the high exceeds it.
- Exit signals execute at the next bar's open.
- One open trade per coin. Maximum hold 7 days.
- v1 costs (fees, spread and slippage tiers).
- Universe: all eligible pairs with 24h qv ≥ 1 M USDT.

**Pass:** net mean > 0 and PF ≥ 1.1 in each of 2023, 2024 and 2025, then 2026.
