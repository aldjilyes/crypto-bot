# TEAMD — original Freqtrade strategies, run unmodified (pre-registered 2026-12-17)

**Source:** github.com/freqtrade/freqtrade-strategies, commit 0e5ccccd (2026-12-05), clone at
/home/claude/ext/freqtrade-strategies (read-only). The copies in /home/claude/ft/user_data/strategies were checked
byte-for-byte with `cmp` and are identical to the repo. **No strategy file is edited.** Parameters are the authors'
defaults or hyperopted values as written in the files. We tune nothing, so all our years are out of sample.

**How the strategy code runs:** freqtrade 2026.11 `StrategyResolver.load_strategy` with a minimal offline config
(runmode=backtest, spot, dry_run). A stub DataProvider serves our local feather files for informative pairs and
timeframes. The resolver then calls `ft_bot_start()`. For each pair it runs `strategy.advise_indicators()`, which
includes `@informative` merging, and then `strategy.ft_advise_signals()`, which covers populate_entry_trend and
populate_exit_trend. Signals come only from the strategy's own code.

## Strategies
These are all .py files in user_data/strategies and user_data/strategies/berlinguyinca.

**Run:** ADXMomentum, ASDTSRockwellTrading, AdxSmas, AverageStrategy, AwesomeMacd, Bandtastic, BbandRsi, BinHV27,
BinHV45 (1m), BreakEven, CCIStrategy (1m), CMCWinner, ClucMay72018, CofiBitStrategy, CombinedBinHAndCluc,
CustomStoplossWithPSAR (custom_stoploss), Diamond, EMASkipPump, FixedRiskRewardLoss (custom_stoploss),
Freqtrade_backtest_validation_freqtrade1, GodStra (12h), Heracles, HourBasedStrategy, InformativeSample (BTC/USDT 15m
informative), Low_BB (1m), MACDStrategy, MACDStrategy_crossed, MultiMa, MultiRSI, PatternRecognition (1d), PowerTower,
Quickie, ReinforcedAverageStrategy, ReinforcedQuickie, ReinforcedSmoothScalp (1m), Scalp (1m), Simple, SmoothOperator,
SmoothScalp (1m), Strategy001, Strategy001_custom_exit (custom_exit), Strategy002–005, Supertrend, SwingHighToSky,
TDSequentialStrategy, TechnicalExampleStrategy, TrendRiderStrategy, UniversalMACD, hlhb, mabStra, multi_tf.

TrendRiderStrategy uses custom_exit and confirm_trade_entry, and its informative pair BTC/USDT:USDT is served from
spot BTC/USDT. multi_tf has no ETH/BTC data, so ETH/BTC is synthesised as ETH/USDT ÷ BTC/USDT. If either fails, the
failure is recorded.

**Skipped:**
- DoesNothingStrategy, which does nothing.
- AlmgrenChrissStrategy and TWAPStrategy. These are execution-algorithm examples that use adjust_trade_position,
  custom_stake_amount and can_short, and position adjustment is not simulated.
- futures/ and lookahead_bias/ folders, as instructed.

## Data
- 149 pairs (/home/claude/ft/pairs.json), 2023-01-01 → 2026-11-30.
- 5m/15m/1h/4h/1d come from the feather files. Missing candles are filled with freqtrade's `ohlcv_fill_up_missing_data`.
- 12h and 30m bars are resampled from 1h and 5m.
- 1m bars come from /home/claude/bd/bars/SYM_1m.npy. Volume for each minute is the 5m volume / 5, and missing minutes
  are filled the freqtrade way.
- No data exists before 2023-01-01, so the first `startup_candle_count` candles of each pair take no entries (warm-up).

## Trade simulation
These rules mirror freqtrade `Backtesting` / `IStrategy.should_exit` (v2026.11), read from the installed source:
- **Signals:** shifted by one candle. A trade enters at the open of candle i+1 when the signal candle i has
  `enter_long == 1` and `exit_long != 1`. One open trade per pair. A trade that exits on candle j can re-enter on j+1
  at the earliest.
- **Exits are checked from the entry candle onward**, at most one exit per candle. The order of checks is:
  1. **Exit signal** (use_exit_signal; `exit_long` of the previous candle and not `enter_long`; exit_profit_only /
     exit_profit_offset evaluated at the open), or `custom_exit`. Fills at the candle open.
  2. **Stoploss / trailing stop.** The stop starts at open × (1 + stoploss). Freqtrade order: only if stop < low
     ("dir_correct") is the stop first raised by custom_stoploss and/or the trailing rules
     (trailing_stop_positive / offset / only_offset_is_reached), using the candle high. Then stop ≥ low triggers.
     - Stop already hit at candle open (stop from earlier candles ≥ low): fill = **min(stop, open)**. This is the
       team rule and is stricter than freqtrade, which fills at the stop.
     - Stop raised inside this candle by its own high: fill = stop. On the entry candle, freqtrade's worst-case rate
       applies.
  3. **ROI** (time-decaying minimal_roi, using trade minutes since entry). Hit when the fee-inclusive profit at the
     high > ROI. Fill = the freqtrade ROI close rate, clamped to [low, high], or the open when a new ROI step starts
     and the open is already above it. ignore_roi_if_entry_signal is respected.
  - **Stop before ROI** in the same candle, including trailing stops. This is the team rule; freqtrade puts a
    trailing stop after ROI.
- Profit ratios inside the strategy logic (ROI, exit_profit_only, custom callbacks) use freqtrade's
  fee-inclusive formula with fee 0.1 %/side, as in a freqtrade backtest on Binance.
- **End of data:** an open trade is force-closed at the last close of the pair's data, as freqtrade does.
- **Hold time:** no maximum beyond the strategy's own rules.

## Costs (net)
`sim.net()`: 0.1 % fee per side plus the spread/slippage tier from `sim.slip(qv24)` (v1 tiers, qv24 at entry) per
side. Stop and trailing exits pay double slippage. Gross = exit/entry − 1.

## Evaluation
- Trades are assigned to a year by entry time: 2023, 2024, 2025, and 2026 (Jan–Nov, final holdout).
- Per year: n, gross mean %, net mean %, win % (net > 0), PF (net), max consecutive losses (net, chronological).
- **7 USDT account**, simulated separately for each year:
  - One position at a time across all pairs, taking the earliest entry after the previous exit.
  - Ties go to the order in pairs.json.
  - The whole balance compounds on net returns.
  - Trading stops once the balance is < 5 USDT.
- **Pass:** net mean > 0 and PF ≥ 1.1 in each of 2023, 2024 and 2025. Only then is 2026 judged.
  This rule was amended before the full run, after a 1-pair smoke test: a year also needs **n ≥ 30 trades** to
  count, so a strategy cannot pass on 1–2 trades.
