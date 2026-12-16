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
