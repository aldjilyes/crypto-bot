# Frozen rules, controlled paper phase (frozen 2026-12-13 13:00 UTC; no change before 30 completed trades per portfolio)
P1 Wake v2 | P2 Wake v2 + dead6 (6h/1%) | P3 G2. Each 7.00 USDT, 100% in ONE coin, one position, Spot USDT, no leverage, stop trading below 5 USDT.
Signal on CLOSED 1h candle i: base=mean Q[i-168..i-3]; w=(Q[i]+Q[i-1])/2/base>=10; 0.01<C[i]/C[i-3]-1<0.25; taker ratio of last 2 candles>=0.5; cooldown 24h per coin. G2: C[i]/C[i-1]<1.05.
Selection: highest w (P3: highest w among G2-passing). Entry close*1.001, fee 0.1% each side. Exit: stop -4%; high>=+3% -> stop to entry then trail 4% under peak; max 48 candles. Stop checked first. Stop fill -0.2% extra; time/dead exit close*0.999.
dead6 (P2): at close of candle i+6, if max high of i+1..i+6 < entry*1.01 -> sell.
Busy/not-selected/G2-fail signals are logged. MFE/MAE recorded. Reviews at 10/20/30 trades. No continuous monitoring; missed candles are replayed from Binance history.

## P4 BASE75 (added 2026-12-13 ~19:50Z, daily, p4_scan.py)
Daily close > highest high of prior 75 daily candles; base width H75/L75-1 < 40%; daily quote vol > 2x base median and > 1M USDT. Entry next 00:00 UTC open (proxy: signal close x (1+slip)). Stop -15%; after +15% stop = max(stop, peak*0.75). Max hold 90 days. Equity<12: one position 100%; else up to 3 slots >= 6 USDT. Fee 0.1%/side, slippage by liquidity 0.05-0.8%, doubled on stops.

## P5 Wake v2 + 6h management (added 2026-12-13 ~20:10Z, scan_live.py)
Same signal/selection as P1. Stop -6%; when high >= entry*1.02 stop -> entry; no trail; forced exit at close of 6th candle.

## P6 Wake + TA (added 2026-12-13 ~22:05Z, scan_live.py)
Wake v2 signal (w>=10, 1%<c3<25%, tk>=0.5) AND RSI14(1h, Wilder) between 50 and 75 AND close > highest high of previous 24 candles. Highest-w qualifying signal. Entry close*1.001. Stop -4%; when high >= entry*1.05 stop -> entry, then trail 5% under peak; max 24 candles. Research: 2025 +0.70%/trade (n44), 2024 +1.11% (n49) on 130-coin universe; fragile (negative without top 5 trades). Live universe = same 39 coins as P1.

## P7 Independent strength (added 2026-12-13 ~22:15Z, p7_scan.py, hourly) — user's top-gainer idea
Universe at each scan: all TRADING halal USDT spot pairs (exclusion list in p7_scan.py) with 24h quote volume > 1M USDT, and 30d median hourly quote > 40k.
Signal at close of 1h candle: BTC 72h return < 0 AND (alt 24h return - BTC 24h return) >= +12% AND alt close > highest high of previous 72 candles AND alt last-24h quote volume >= 1.5x (prior 7d hourly mean x 24). One signal per coin per 24h; highest rs24 taken; one position.
Entry close*1.001, fee 0.1%/side. Stop -4% (fill stop*0.998); at +5% stop -> entry, then trail 5% under peak; max 24 candles (exit close*0.999).
Research: 2024 +1.06%/trade n97 acct 7->17.27; 2025 +1.05% n83 acct 7.74; 2026 +0.53% n79 acct 11.56.
CORRECTION 2026-12-13 22:35Z (before any P7 signal/trade): research candidates also required BTC 24h return < 0; live script omitted it. Added "BTC 24h < 0" to the P7 regime condition so live = research. No trades affected.
Re-test same day on all ~450 halal coins (any volume, liquidity-based slippage): P7 rs>=12 mean 2024 +0.22%, 2025 -0.25% (liquid only +0.38 / -0.15). Earlier +1.06/+1.05 was sensitive to universe and cooldown details -> P7 graded B- (fragile). Reach-10 test: from 7 USDT at 24 monthly starts (2024-25), reached 10 before 5 in 15-16 of 24 (median ~42 days), busted in 8.
UNIVERSE CHANGE 2026-12-13 22:40Z (user request, before any P7 trade): P7 now scans all TRADING halal USDT pairs (~450) with any volume; liquidity filter removed. Paper fills still assume close*1.001; real fills on thin coins will be worse.
UNIVERSE FIX 2026-12-13 23:20Z: excluded ~127 tokenized stocks/ETFs (base ending in B, e.g. AMDB, SQQQB) and YB/BB (yield). They are not crypto; no trades affected.

## P8 Strong independent strength + tight trail (added 2026-12-15 ~19:50Z, p8_scan.py, hourly)
Same as P7 (BTC 24h<0 and 72h<0, close > 72h high, v24>=1.5, all halal crypto coins) but rs24 >= +20%. Stop -5%; at +3% stop -> entry, then trail 3% under peak; max 24 candles.
Research (all ~327 coins): mean/trade 2024 +0.85% (n192), 2025 +1.22% (n243), 2026 -0.06% (n417); 7 USDT acct 14.05 / 28.92 / 4.80. Chosen as best of 18 P7 variants -> overfitting risk; neighbours with rs>=20% mostly positive 2024-25, all ~negative 2026.

## P9 Dip off the low (added 2026-12-15 ~22:10Z, p9_scan.py, hourly)
All halal crypto USDT pairs with 24h volume > 300k. Signal at 1h close: 72h return <= -7.67%, close <= 30-day high x (1-0.3858), and close between +13.55% and +22.52% above the 30-day low. Most liquid signal taken, one position, one signal per coin per 24h.
Entry close*1.001; take profit +5%, stop -4% (same candle -> stop first), max 24h. Fee 0.1%/side.
Research (148 coins, hourly, ambiguity = loss): mean/trade 2024 +0.46% (win 53%), 2025 +0.46% (53%), 2026 +0.32% (51%); signals on 118/179/183 days. Account from 7 USDT fragile (bust in 2024 and 2025 sims because losses cluster on market down days).
