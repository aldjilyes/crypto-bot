# TEAMB-07 — Market-wide shock → high-beta overshoot rebound (BTC-shock reaction) (pre-registered)
**Idea.** In market-wide flushes (cascading liquidations on perps), the most levered, illiquid alts overshoot their
beta-implied move; spot liquidity providers are rewarded over the following hours.

**Rules.** Shock hour k: market median 1h return <= −S (S as below). Per-coin beta from previous 720 h to the market median
(>= 500 valid). Candidates: eligible, qv24 >= 10 M, beta >= 0.8. overshoot = r_i − beta_i × market 1h return.
Pick the most negative overshoot; trade only if overshoot <= −0.02. Global cooldown 6 h (one trade per shock episode).

**Grid (4).** S ∈ {0.015, 0.025} × exit ∈ {U1: stop 6 %, TP 4 %, max 6 h ; U2: stop 6 %, no TP, max 12 h}.
**Selection.** Common rule. (n may fall short of 100 in calm years — recorded as failure on count if so.)
