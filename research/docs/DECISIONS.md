# Research decisions log

## 2026-12-16 — Plan approved with mandatory amendments (user)
1. **Historical universe:** built from TRADING + BREAK/delisted symbols and archive dates. Today's active list is never used as the historical universe.
2. **aggTrades:** used only for executed trade flow and taker activity. No claims about order-book depth or liquidity reconstruction.
3. **2026 holdout:** hypotheses, parameters, code versions and selection rules are frozen (git tag) before 2026 is opened. Nothing is optimized or modified after viewing holdout results. Any change requires a new future out-of-sample period.
4. **7 USDT execution:** every simulated trade checks position risk, fees, minimum notional and LOT_SIZE. Trades that cannot meet them are skipped and logged.
5. **Paper trading:** 30 trades is an operational milestone, not proof. Forward results continue, with uncertainty reported, before any real capital is considered.

**Also required:**
- Record every experiment, including failures.
- Run multiple randomized baselines with matched frequency, exits and market conditions.
- Report confidence intervals and sensitivity.
- Never change acceptance criteria after seeing results.
- No real trades, no trading API keys.

## 2026-12-16 — Phase 1 decisions
- Wake v2 is **rejected**: negative after realistic gap fills (see PHASE1_REPORT §1.2 A1).
- dead6 is **unverified**: no reproducible code or logs exist.
- Previous families are treated as contaminated on 2024–2026.
- Development year for new hypotheses: 2023. Walk-forward on 2024 and 2025. 2026 is the holdout.

## 2026-12-16 22:50 Algiers — Research universe vs halal check (user)
- Strategy research and backtests use **all coins** in the historical universe, including delisted ones.
- Excluded from research as unsuitable instruments, not as a Sharia judgement: Binance leveraged tokens (UP/DOWN/BULL/BEAR) and stablecoin/fiat pairs.
- The halal check is applied **at the time of buying**. Every live signal names the coin, and the user checks it before entering. Registry statuses stay PENDING_REVIEW until the user decides.
- The user authorized starting Phase 4: execution engine, frozen acceptance criteria and randomized baselines. Phase 5 tests follow.
- Daily morning market report added (06:41 Algiers).

## 2026-12-17 — Engine clarifications (made before any result was viewed)
- `account()` uses min notional = max(5 USDT, the pair's listed value). The current filters list 1 USDT for 37 pairs, but historical filters are unknown, so the conservative value is used, consistent with criteria §A.7.
- Fixes that do not change any rule: a rolling-median memory fix (pandas instead of a 288-wide window copy), and a chunked bootstrap for large n.

## 2026-12-17 — EXP-001 (H1) and EXP-002 (H2) rejected at dev (2023)
- 20/20 configurations are negative after costs.
- Gross edge: −0.18 % to +0.22 % per trade, against about 0.55 % round-trip costs.
- Lesson for later hypotheses (it does not change the criteria): an intraday entry on this universe must have a gross expectancy well above about 0.6 % per trade to survive costs.

## 2026-12-17 — EXP-003 (H3), EXP-004 (H4), EXP-005 (H5) rejected at dev (2023)
- All 12 configurations are negative after costs.
- **Notable:** H3 (breakout, then pullback to the level; stop 6 %, target 15 %) has a **positive gross** mean of +0.42 % per trade over n = 8,456. Net it is −0.04 %, because round-trip costs are about 0.45 %.
- H4 with M = 40 % has gross +0.24 % (n = 167), net −0.07 %.
- A live spread snapshot (2026-12-17) shows median half-spreads well below the frozen slippage tiers: about 0.04 % vs 0.10 % for the 2–10 M tier, and 0.07 % vs 0.25 % for the 0.5–2 M tier. A forward spread log now runs hourly.
- **Not done:** the criteria were not changed, and H3/H4 were not re-scored. A criteria-v2 cost model may be proposed after enough spread data, and would apply only to hypotheses registered afterwards. Any H3-derived hypothesis must treat 2023 as already seen.
- The 37 USDT account track (user request) is reported next to 7 USDT. It does not change any gate.

## 2026-12-17 01:00 — EXP-006 and EXP-007 rejected; crash-bounce downgraded
- EXP-006: the regime filter does not rescue H3/H4 (2024 +0.16 %, 2025 −0.69 % for H3).
- EXP-007: the crash-day bounce is concentrated in 3–4 days. A one-position trader taking the first signal of each day: 2024 +5.05 % (n 10), 2025 −3.24 % (n 15). It is no longer called proven.
- Live scanner: crash-day alerts relabelled "⚠️ يوم انهيار / مراقبة" instead of "صفقة".
- **Status after 7 experiments (51 configurations): no rule passes. No strategy is approved.**

## 2026-12-17 01:30 — Strategy direction changed: intraday → trend/allocation (user asked to change the whole strategy)
- EXP-008 (altcoin trend following) and EXP-009 (weekly momentum rotation) are rejected.
- EXP-010: an MA50 trend filter on BTC and on ETH is positive in 2023, 2024, 2025 **and** in the 2026 holdout, which was opened once after the freeze commit. It is **not approved**: there are too few trades for statistical gates. Forward paper tracking starts; its state is in the morning report.

## 2026-12-17 01:30 — EXP-011 (H6) and EXP-012 (H7) rejected at dev
All 8 configurations are negative in 2023. Total so far: 12 experiments, 63 configurations, 0 approved intraday rules. EXP-010 (MA50 on BTC/ETH) remains the only promising rule, and it is not intraday.

## 2026-12-17 01:50 — EXP-013 (panic-flush rebound) rejected on the 2026 holdout (−0.15 %, PF 0.93)
Also recorded: chasing fast 15-minute rises is negative before costs (the move reverses on average). 13 experiments, 64 configurations: no approved intraday rule.

## 2026-12-17 — Team B (independent, from zero): 8 hypotheses / 32 configs, none passes
Details are in research/experiments/TEAMB-*. TEAMB-06 (peer-cluster lead-lag) was positive gross in 2023/2024 but failed in 2025.

## 2026-12-17 09:10 — EXP-014 (TEAMB-06 strict) rejected: 2024 −0.18 %, 2025 −1.09 %.

## 2026-12-17 11:15 — EXP-015 (H3 under v2 costs) rejected on the 2026 holdout (−0.70 %, PF 0.81)
H3 is closed. Running count: 15 lead experiments plus 8 Team B; no approved intraday or short-term rule. EXP-010 (MA50 on BTC/ETH) stays on forward paper tracking.

## 2026-12-17 16:10 — EXP-016 (funding squeeze) rejected in validation (2024 −0.39 %, 2025 −0.90 %); the 2023 gain came from TRB.
Also recorded, from a pump persistence study (+15 % in 4 h, liquid coins): the next-24 h median is −7.2 % (2023), −4.5 % (2024), −6.7 % (2025), −9.3 % (2026); the share still up after 24 h is 27 / 35 / 28 / 25 %. Night share of pump starts (19:00–07:00 Algiers) is stable at 42–44 %.

## 2026-12-17 16:30 — EXP-017 (buy after a pump fully fades) rejected at dev (−0.32..−0.60 %).

## 2026-12-17 17:10 — EXP-018 (Binance announcement events) inconclusive/rejected: too few usable positive events; tag removals negative.

## 2026-12-17 18:00 — EXP-019 (futures positioning: OI, long/short ratios) rejected at dev; all 8 configurations negative.
Live scan now posts Binance delisting/monitoring-tag announcements as warnings.

## 2026-12-17 18:45 — TA study (user-directed; 2026 as dev, 2025/2024 out of sample): no tradable edge.
There are +5 % moves in 170–240 coins a day, but the indicator-based hit rate (+5 % before −3 %) out of sample is 29–36 %, against a 44 % break-even. The crash-day leaf R1 is rejected. The morning report now includes a daily classic TA scan, labelled untested.

## 2026-12-17 17:45 — EXP-020 (the user's daily TA plan on active coins) rejected: negative in all 4 years for every rule and exit. The morning-report TA section is relabelled watch-only.

## 2026-12-17 18:35 — Pair search: 39,325 cells, none ≥ 46 % in all of 2024–2026. The best cell (EXP-021) failed the clean 2023 test (−0.51 %). Rejected.

## 2026-12-17 18:40 — EXP-022 (support bounce / false breakdown with targets at resistance) rejected at dev: gross ~0, net −0.45..−0.54 %.

## 2026-12-17 19:55 — Open-source strategies (freqtrade-strategies: ClucMay72018, BinHV45, Strategy002, hlhb), re-implemented with default params: all negative net in 2023. The ClucMay liquid-only follow-up (EXP-024) is negative in 2024 and 2025. Running the third-party strategy code directly was blocked by a safety check.

## 2026-12-17 — Team C (support/resistance): 33 scenarios / 130 configurations. 12 passed 2023; all failed 2024 and/or 2025. The 2026 holdout was not opened. The user's S/R rulebook gave +2.07 % in 2023, −1.66 % in 2024 and −1.92 % in 2025.

## 2026-12-17 — Team D: 52 ORIGINAL freqtrade-strategies (unmodified code, signals from freqtrade's own resolver; cross-checked against freqtrade's offline Backtesting). None passes. No strategy is net positive in 2025. Seven were positive in 2023 and 2024 (bull-market exposure), then all failed in 2025.

## 2026-12-17 22:35 — EXP-025 (Team D TA strategies gated by BTC > MA50) rejected: negative in both 2025 and 2026 for all 7.

## 2026-12-17 23:00 — EXP-026 (morning mid-pump buy plus altcoin breadth) rejected at dev; the breadth filter made it worse.
