# Round 5 review (13 Dec 2026) — dev 2025, validation 2024, no 2026
Universe: universe150 minus non-halal (~130 coins), liquid only (past 30d median hourly quote > 40k USDT). Entry next-candle open. Code: review.py. Raw: r5_bnb.jsonl, r5_whale.jsonl.
## Audit
- Costs: Wake10+v2 exit mean/trade 2025: zero cost +0.23%, BNB-fee cost (0.20% RT) +0.01%, our old cost (0.30% RT + 0.1% on stops) -0.12%. Costs alone erase the edge.
- Entry at close vs next open: no material difference.
- Intrabar order (stop-first vs tp-first): no difference for v2 (no TP).
- P5 exit on this wider universe: -0.43% (2025) / -0.53% (2024) => earlier P5 result (+1.03%) depended on top-third liquidity subset. P5 status downgraded.
## Families (BNB cost), mean % per trade 2025 / 2024
- Looser Wake (w>=5, w>=3) + v2: +0.10/+0.05, +0.13/+0.05 (PF ~1.05, too small; accounts die).
- Hit-and-run scalps (TP=SL 1.5/2/3%): all -0.2..-0.8 both years (C).
- EMA50/200 + RSI pullback: negative both years (C). RSI oversold bounce: negative (C). Fib 50-61.8 pullback: negative (C).
- Whale proxies: net taker-buy accumulation (orig params) +0.11/+0.04, account 8.65/7.15; but 1 of 45 neighbour settings positive in both years => noise (C). Whale burst: negative (C).
- 24h breakout + 3x volume: +0.10/-0.07 (C).
## Not testable with our data
- News (no historical news dataset), on-chain whale wallets (needs paid data e.g. Arkham/Nansen).
## Verdict
No validated edge. Entry signals tested so far are ~0 before costs; fees ~0.2%/trade decide the result.

## Side plan: technical analysis, target >= 5% (TP/SL, max 24h), BNB costs. 2025 (2024 check)
Signals/day across ~130 liquid halal coins: trend-breakout 7.3, BB squeeze 1.6, RSI50+MACD 4.4, EMA20 pullback 8.0, Donchian-48h 5.6, daily 20d breakout 2.0, 24h breakout+vol 8.9.
Hit rate of +5% before -3% stop: 33-42% (breakeven needs ~40%). All 2025 means negative (-0.04 .. -0.78%/trade). Only Donchian48 slightly positive in 2024 (+0.03..+0.12), negative 2025. Verdict C.

## Wake (w>=5/10) + TA filters (1330 configs: 10 filters up to 3 at a time x 7 exits incl. trailing to let winners run). Dev 2025, val 2024
- Wake w>=5 candidates: 4.4/day. Reach +5% before -3%: 32-33%; +10% before -4%: 17%; +15% before -5%: 10% (both years).
- 590/1330 configs positive in 2025; 85 positive in both years vs ~70 expected by chance; rank corr 2025-vs-2024 0.40.
- Top 10 chosen on 2025 (+1.6..+2.7%/trade, mostly 20-day-high breakout + taker>=0.55) average -0.10% in 2024 => overfit.
- Best both-year candidates (small n 40-60): w>=10 + RSI 50-75 + 24h breakout + trailing (+0.5..+1.2%/trade); fragile, excl. top 5 trades negative. Verdict B- (watch only).

## New Binance spot listings (Team B 1m data, non-meme: 2024 n35, 2025 n72)
- First-minute jump from listing open: median +379% (2024), +94% (2025): not reachable manually.
- Buying at first-minute close -> +60 min: median -3.3% / -3.4%; -> +24h: -4.0% / -13.1% (only 40% / 28% up).
- Buying 1h after listing -> 24h: median +0.9% (2024), -7.2% (2025). After day 1 -> day 3: -4.3% / -7.5%.
- Verdict C for buying listings on spot. Announcement timestamps not available historically; coins are not tradable on Binance spot before listing anyway.

## BTC lead-lag (after BTC 1h >= +1.2/1.5/2%, buy liquid alts; laggards vs leaders), dev 2025 / val 2024
- Coin-level rows overstate n (all coins move together); evaluated per BTC event hour.
- Leaders (alt 1h > 1.5x BTC), hold 12h stop 5%: BTC>=1.2%: +0.39%/event (t0.8) 2025, -0.17% 2024. BTC>=1.5%: +0.69% / +0.17%. BTC>=2%: +0.68% (n25) / +0.97% (n44, t1.4).
- One-position account buying the strongest coin: 2025 7 -> 16.6..25 ; 2024 ends ~4.9 (floor) in most variants.
- Laggards: no better. Verdict B- : BTC>=2% & leader & 12h hold is positive both years but t<1.6 and only ~1 event per 1-2 weeks.

## Independent strength (alt strong while BTC weak) — best family so far, grade B
Signal (closed 1h candle): BTC 72h return < 0; alt 24h return minus BTC 24h return >= +8% (or +12%); alt close > highest high of previous 72h; alt 24h quote volume >= 1.5x its prior-7d hourly average x24; liquid (30d median hourly quote > 40k); one per coin per 24h. Entry next open. Exit: stop -4%, at +5% stop->entry then trail 5% under peak, max 24h. BNB costs.
- rs>=8%: 2024 n156 +0.60%/trade (t1.0) acct 7->11.93; 2025 n125 +1.08% (t1.3) acct 7->9.35; 2026 (extra) n123 +0.31% acct 4.82.
- rs>=12%: 2024 n97 +1.06% acct 17.27; 2025 n83 +1.05% acct 7.74; 2026 n79 +0.53% acct 11.56.
- Win rate 37-45%, avg win +6..+10%, avg loss -4%. Neighbouring settings (rs 8-20%, vol filter on/off) mostly positive both years. Weakness: t-stats ~1, top-5 trades matter. Frequency ~2-3 per week.
- Same idea with BTC 24h<0 instead of 72h: weak/negative -> regime defined over 3 days matters.

## Wake v2 audit (one change at a time; ~130-coin liquid halal universe; 2025 dev / 2024 val; BNB costs)
- Baseline: 2025 n519 +0.01%/trade, 2024 n551 -0.21%; win 36%. No edge on the wide universe.
- No single change is positive in both years with meaningful size: median-volume base (+0.21/-0.09), single-candle w (+0.02/+0.07), c3 cap 15% (+0.10/-0.13), taker>=0.55 (+0.13/-0.49), later entry (+0.24/-0.34), stop 6% (+0.10/-0.01, win 43-45%), ATR stop, longer trail, shorter holds, different selection: none.
- Regime: Wake when BTC 72h < 0: +0.52 / -0.00 vs BTC 72h > 0: -0.01 / -0.45. With stop 6%: +0.23 / +0.38 (win 41/47%). Consistent with P7: strength during BTC weakness is better.
- Structural error: with 7 USDT and 5 USDT minimum, ~8 straight -4.45% losses end the account; at 36% win rate that run is likely within a year, so accounts die even when the mean is ~0.

## All ~450 halal coins (downloaded 2024-2026 hourly, any volume; slippage 0.05-1% by liquidity, doubled on stops). Goal metric: 7 -> 10 before 5 (24 monthly starts 2024-25)
- P7 rs>=12 (BTC 24h<0 and 72h<0): mean 2024 +0.22% / 2025 -0.25%; reach 10 in 16/24 starts (median 42 days), bust 8. Liquid only: +0.38/-0.15, 15/24, bust 8.
- P7 rs>=8: 9/24 (all) or 13/24 (liquid); busts 8-15.
- Wake v2: 4/24 reach 10, 20 bust. Wake + BTC72<0 stop 6%: 2-3/24.
- Earlier P7 numbers (+1.06/+1.05) were sensitive to universe and cooldown order -> fragile (B-). Live P7 bug fixed: BTC 24h<0 added to match research.

## Round 7 (all ~450 halal coins, 2024-25, reach-10 metric) 
- Daily top gainer (+20..60% day) next-day: negative all exits, reach10 3-4/24.
- 7-day relative strength vs BTC >=30%: negative. New 7d high + 2x volume: negative. Wake on illiquid coins: negative. Volume ignition in quiet coins: negative means (13/24 reach10 with wide exit = luck).
- Capitulation bounce (coin -30% in 72h, then +8% off 72h low): mean +2..+5%/trade, win ~70%, BUT concentrated on market-wide crash days (>=10 coins at once): 2024 4 days +4.17%/trade, 2025 6 days +4.74%. Normal days: 2024 -0.57%, 2025 +0.96%. Grade B- as a rare EVENT plan (4-6 times/yr). Live: p7_scan.py now counts such coins hourly and flags when >=10.

## Daily top-loser bounce (all ~450 halal coins; loser must be <= -10% in 24h)
- A top loser exists on 185 (2024) / 275 (2025) days.
- Buy #1 loser at daily close, or #1-#3, or after a green hour, or after +5% off the 24h low; exits TP3/SL3 12h, TP5/SL5 24h, TP8/SL6 48h, trail: ALL negative both years, -0.9% to -2.1% per trade, win 31-41%. Same on non-crash days. Verdict C: losers keep losing; only market-wide crash days bounce.

## Round 8 (all ~450 coins): second leg after pump, trend pullback (2 variants), Wake only 14-24 UTC: all negative both years (reach10 <= 7/24).
## Daily breakouts, all ~450 coins, reach-10 metric (signals 2024-25)
- BASE75 (75-day tight base <40%, 2x volume, stop 15%, trail 25% after +15%, 90d): 2024 n42 mean +55% (median +35%), 2025 n20 mean +7.5% (median -5%). From 7 USDT: reached 10 in 21/24 monthly starts, 0 busts, but median 249 days. Tight 50-day base: 20/24, 1 bust, 235 days. Loose breakouts (any width) and 20-day breakouts: bad.
- Trade-off: P7 fast (~42 days) but 8/24 busts; BASE75 slow (~8 months) with 0 busts. Strong dependence on bull phases (2024).

## Gradual "staircase" rallies (the EDEN gap), all ~327 crypto coins, 2024-25
Signals: higher 6h-lows three blocks in a row, close within 5% of 24h high, 24h gain 8-60% (variants: no volume spike w<5, 6 of 8 higher-low hours, BTC 72h<0). 6-26 signals/day.
All negative both years (-0.1% to -1.8%/trade), reach10 at most 11/24 with 12 busts. Verdict C: Wake missing these is not a lost edge; buying gradual rallies after they are visible loses on average.

## 2026-12-14: live pump-alert rule tested on history (148 coins; model fitted on 2025 -> 2024 & 2026 out-of-sample)
Rule: score >= top1% (or top0.1%) threshold, then 1h close above prior-3h high within 24h, stop = closer of 6h low / -6%.
- top1%: P5 exit -0.50/-0.41/-0.52%/trade (2024/25/26), trailing -0.55/-0.35/+0.01, hold24 -0.90/-0.98/-0.45.
- top0.1%: P5 -1.11/-1.07/-0.95, trailing -0.40/-0.05/+0.20, hold24 -1.57/-0.54/-0.50.
Verdict C as a trade rule; kept live only as alerts (user request). Wake on all coins (earlier): -0.31/-0.19.
Live alerts added: wide_wake.py (Wake on ~270 halal coins), pump_watch.py on all halal coins >200k/day with PUMP_EARLY (top1%).

## Near-daily setup search (2026-12-14): 148 coins, 14 features x quintiles (edges from 2025), all pairs = 3708 rules firing on >=250 days of 2025; exits stop6/6h and stop8/24h; costs incl.
- Positive in 2025: 6 of 3708 (best +0.30%/trade). Positive 2025&2024: 5. Positive all 3 years: 1 (3-day loser + slightly above 30-day low, stop8/24h): +0.17/+0.03/+0.06%/trade = ~zero.
- Top 10 chosen on 2025 -> 2024 mean -0.12%, 2026 -0.31%.
Verdict: no near-daily price/volume setup with an edge. Only weak hint: oversold-but-not-at-low mean reversion over 24h.

## 2026-12-15 CRITICAL CORRECTION: 1-minute re-simulation
Hourly-bar backtests that update a trailing stop from the candle high were optimistic (they assume the high came before the low and fill at the stop even when the next open is below it).
Re-simulated on 1-minute Binance data (24h after each signal, stop/trail updated every minute, fill = min(stop, open)):
- P8 (rs>=20%, s5/a3/t3): 2024 -0.38%, 2025 -0.05%, 2026 -0.09% per trade (win 54-56%). Hourly backtest had +0.85/+1.22/-0.06.
- P7 rule (s4/a5/t5) on rs>=20% signals: -0.03/-0.17/-0.48. Wider trail (8%) worse: -0.11/-0.16/-0.85.
- "Dead coin big candle" chase (ARK-type, 1h >= +15%, 10x volume, flat 72h): hourly sim looked +3%/trade with 3% trail; 1-minute sim -0.23/-0.68/-0.58 (3% trail) and worse for wider trails (12%: -2.6..-3.0).
Conclusion: no tested rule has a positive edge after realistic execution; tighter trailing stops are the least bad. All earlier hourly results with trailing exits (incl. live paper P7/P8 fills) should be treated as optimistic.

## 2026-12-15: crash-day bounce verified on 1-minute data (only rule that survived)
Signal: coin -30% in 72h then +8% off 72h low with green hour, on days with >=10 such coins (market-wide crash). 10 crash days 2024-25, 693 coin signals. Entry next minute open +0.2% slip, fees.
- hold 24h, stop -8%: 2024 +5.85%/trade (win 79%), 2025 +8.79% (win 81%); 8 of 10 crash days positive.
- stop 8%, +5% -> BE, trail 3%: +2.68% / +4.44% (win 84-90%).
Caveats: only current listings (survivorship), 4-6 events/year, in backtest the ">=10 coins" day count uses the whole day (live counter requires >=10 at the same hour).
User's real trade: DODO stopped at -5% (2026-12-15 ~21:20Z).

## 2026-12-16: P9 (dip off the low) verified on 1-minute data, one trade per day (first signal, most liquid on ties)
Days with a signal: 119 (2024), 179 (2025), 184 (2026).
- TP5/SL4 24h: +0.30% / +0.56% / -0.33% per trade (win 51/53/45%); 7 USDT acct 9.01 / 16.19 / 4.90.
- TP6/SL5: +0.47% / +0.63% / -0.32%; acct 10.57 / 17.21 / 4.90.
- With BTC above its 30-day average: TP5/SL4 +0.40 / +1.02 / +0.06 (n 29/55/55 per year, ~1/week).
- With BTC 72h > -3%: +0.76 / +0.70 / -0.15.
Verdict: second-best rule; works 2024-25, fails in the 2026 bear market; BTC filter brings 2026 to ~0 at the cost of frequency. Grade B-.
