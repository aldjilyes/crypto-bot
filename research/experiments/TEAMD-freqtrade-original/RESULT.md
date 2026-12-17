# TEAMD result: original Freqtrade strategies, unmodified (2026-12-17)

**Verdict: 0 of 53 strategies pass.** Run so far: 52, with Strategy001_custom_exit still running (see below).
- No strategy has net mean > 0 and PF ≥ 1.1 (with n ≥ 30) in each of 2023, 2024 and 2025.
- 2026 was therefore not judged for any strategy, although its numbers are in the table for completeness.
- Every strategy has a negative net mean in 2025, and in 2026 as well.

Full table: `results/table.md` and `results/table.csv`. Trades: `results/trades/*.csv.gz`. Per-strategy JSON:
`results/summary/`. Rules: `spec.md`.

## Near misses: 2023 and 2024 positive, collapse in 2025
Each cell is net mean % / PF.

| Strategy | TF | 2023 | 2024 | 2025 | 2026 (info) |
|---|---|---|---|---|---|
| UniversalMACD | 5m | +0.47 / 1.71 | +0.19 / 1.19 | −1.01 / 0.49 | −0.07 / 0.95 |
| ReinforcedAverageStrategy | 4h | +1.23 / 1.41 | +1.14 / 1.33 | −1.98 / 0.48 | −1.26 / 0.65 |
| AverageStrategy | 4h | +0.88 / 1.34 | +0.80 / 1.27 | −1.35 / 0.62 | −1.23 / 0.62 |
| GodStra | 12h | +3.67 / 1.81 | +1.84 / 1.33 | −2.89 / 0.70 | −4.47 / 0.51 |
| Low_BB | 1m | +0.41 / 1.27 | +0.53 / 1.38 | −0.13 / 0.92 | −0.23 / 0.86 |
| PatternRecognition | 1d | +2.66 / 1.55 | +0.38 / 1.06 | −2.54 / 0.70 | −1.59 / 0.79 |
| CombinedBinHAndCluc | 5m | +0.26 / 1.24 | +0.07 / 1.04 | −0.34 / 0.79 | −0.08 / 0.93 |

All of these are long-only trend or mean-reversion systems. They made money in the 2023–24 bull market and lost it in
2025–26. That is market beta, not a robust edge.

The scalpers fail in every year:
- Scalp, SmoothScalp, CofiBit, TechnicalExample, ASDTSRockwell, EMASkipPump and MultiRSI have PF 0.03–0.6.
- Their gross edge is about 0 to +0.1 % per trade, while costs are about 0.4–0.5 % round trip.
- Several of them take 100k–750k trades a year across 149 pairs.

## Load and run status
- **Ran:** 52 strategies over 149/149 pairs, with no pair errors.
- **Skipped (3):**
  - DoesNothingStrategy (no signals).
  - AlmgrenChrissStrategy and TWAPStrategy. These are execution-algo examples using adjust_trade_position,
    custom_stake_amount and can_short, and position adjustment is not simulated.
- **BreakEven:** loaded, but its signals are empty by design, so it has 0 trades.
- **Load workarounds.** No strategy file was edited; each workaround is in run.py:
  - GodStra: `from numpy.lib import math` fails on numpy 2. Fixed with an environment shim, `numpy.lib.math = math`.
  - Heracles and GodStra need the `ta` package, so `pip install ta` was run.
  - FixedRiskRewardLoss defines no timeframe; it was run with config timeframe = 5m.
    - Its custom_stoploss uses `Index.get_loc(method=)`, which was removed from pandas. The error is swallowed by
      freqtrade's safe wrapper, so it runs with its −90 % stop.
    - It was run on the fast path, after checking on 3 pairs that this gives identical trades.
  - multi_tf: freqtrade's own resolver cannot find it, because the file says `class multi_tf (IStrategy)` with a
    space. Only the resolver's text pre-check was patched.
    - ETH/BTC was synthesised as ETH/USDT ÷ BTC/USDT, and 30m was resampled from 5m.
  - TrendRiderStrategy: its BTC/USDT:USDT informative pair was served from spot BTC/USDT. Its custom_exit and
    confirm_trade_entry run on the callback path.
- **CustomStoplossWithPSAR:** ran on the callback path.
  - The strategy's custom_stoploss formula (abs of −sar/rate) never raises the stop under freqtrade 2026 semantics.
  - So it trades with stoploss −20 % and no ROI, and holds for weeks.
  - That explains its 2023 result (+30.8 %/trade, a bull-market hold) and its large losses later.
- **Strategy001_custom_exit:** still running at report time on the callback path (Python loop per 5m candle). Its
  numbers will be in `results/summary/Strategy001_custom_exit.json` and in `results/table.md` after re-running
  `python report.py`.
  - Strategy001 itself, with the same entries but no custom_exit, fails all years: net −0.28 / −0.40 / −0.62 %.

## Fidelity check against freqtrade's own backtester
`crosscheck/ft_backtest_offline.py` runs freqtrade's real `Backtesting` engine offline, with patched exchange markets
and no network. It covered BTC, ETH and SOL for 2023-02 → 2023-12, and the results were compared with run.py
(`crosscheck/compare.py`).

**ClucMay72018 (40 trades) and Strategy002 (34 trades):**
- Entries, exit candles and exit reasons match 100 %.
- Exit prices differ only by freqtrade's tick rounding.
- Gross means: 0.804 vs 0.803 % and −0.205 vs −0.204 %.

**hlhb (trailing stop):**
- 37 of 37 entries and exit candles match. The one trade only freqtrade has is a timerange boundary artefact.
- One trade differs by design: we check the trailing stop before ROI, while freqtrade checks ROI before the
  trailing stop.
- Gross means: −0.211 vs −0.167 %.

**Diamond:**
- 121 trades match.
- The 4 trades only freqtrade has are on the first day of its timerange: our continuous run already held a position
  there.
- One trade differs only at the end of the timerange, where freqtrade force-exits.

**Fast vs callback path:** run.py's vectorised fast path and its candle-by-candle callback path produced identical
trades for 7 strategies on 6 pairs.

## Caveats and differences from freqtrade
- **Stop fills.** Team rule: when the stop is already hit at the open, the fill is min(stop, open); freqtrade fills
  at the stop. Also, stops (trailing included) are checked before ROI, whereas freqtrade checks ROI before a trailing
  stop. Both rules are stricter or equal, and they make little difference to the averages.
- **Costs.** Net uses `sim.net`: 0.1 % fee per side plus the v1 slippage tier per side, with double slippage on stops.
  ROI and exit_profit_only thresholds inside the strategy use freqtrade's fee-inclusive profit at 0.1 %.
- **Exposure.** There is no global max_open_trades: every signal on every pair is a trade. The 7 USDT account takes
  one position at a time, picking the earliest entry with ties in pairs.json order, so its result depends on
  ordering.
  - Nearly all accounts end at about 4–5 USDT, the stop-trading floor.
  - The only years an account grew were 2023 runs in a bull market: AwesomeMacd 23.9, FixedRiskRewardLoss 25.1,
    Heracles 17.0, PatternRecognition 15.9 and mabStra 14.7. None of these survives 2025.
- **Data.**
  - The fixed universe of 149 pairs comes from the 2023 metrics list, so it has some survivorship and selection bias.
  - Data starts 2023-01-01, so there was no pre-2023 warm-up; the first startup_candle_count candles take no entries.
  - Volume is quote volume / close.
  - 1m volume is the 5m volume / 5, used by BinHV45, CCI, Low_BB, Scalp, SmoothScalp and ReinforcedSmoothScalp.
  - Trades open at the end of the data are force-closed at the last close.
- **Trade mocks.** For callback strategies, the trade object passed to custom_* callbacks is a mock. It is not
  freqtrade's LocalTrade, but it has the commonly used fields.
- **Timing.** In a separate run, the processes were stopped by the session pause. Strategy001_custom_exit and the five
  fixed-up strategies were therefore re-run (run3.log). The other results come from run.log.
