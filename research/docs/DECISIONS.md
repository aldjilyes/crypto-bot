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
