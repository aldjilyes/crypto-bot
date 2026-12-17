# TEAMB-02 — BTC impulse → high-beta laggard catch-up (pre-registered)
**Idea.** Information arrives in BTC first; alts with high historical beta that have not yet reacted within the same
hour should catch up (lead-lag through slow arbitrage of small books). Uses only same-timestamp closed data.

**Rules.** At each hourly close where BTC 1h return >= G.
beta_i = OLS beta of coin hourly returns on BTC hourly returns over the previous 720 h (rows k-720..k-1, >= 500 valid).
Candidates: eligible, qv24 >= 10 M, beta >= 1.0, coin 1h return available.
lag_i = beta_i × rBTC − r_i (1 h). Pick the max lag; trade only if lag_i >= 0.5 × rBTC.
Global cooldown: none (top-1 per hour); per-coin cooldown 6 h.

**Grid (4).** G ∈ {0.01, 0.02} × exit ∈ {Y1: stop 4 %, max 2 h ; Y2: stop 4 %, max 6 h}.
**Selection.** Common rule.
