# TEAMB-01 — Cross-sectional 24 h residual reversal (pre-registered)
**Microstructure idea.** Small/mid caps that fall far more than the market in 24 h without a market-wide move are often
hit by forced/impatient sellers (liquidations on other venues, unlocks, single large holders) in thin books; liquidity
providers are paid to absorb this, so the idiosyncratic loser partly mean-reverts over the next day.

**Rules.** Signal times: every 4 h bar close (00,04,08,12,16,20 UTC).
Candidates: eligible, qv24 >= 5 M USDT, listing age >= 30 d, close available for the signal hour and 24 h before.
resid = r24(coin) − market median r24. Pick the coin with the lowest resid; trade only if resid <= −T.
Per-coin cooldown 24 h.

**Grid (4).** T ∈ {0.10, 0.20} × exit ∈ {X1: stop 6 %, TP 6 %, max 24 h ; X2: stop 6 %, no TP, max 24 h}.
**Selection.** Common rule (CONVENTIONS.md).
