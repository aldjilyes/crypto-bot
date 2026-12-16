# EXP-001 — H1 Abnormal volume expansion (pre-registered 2026-12-16, before any run)
Criteria: ACCEPTANCE_CRITERIA v1 (pinned in FROZEN_REFS.md). Timeframe: 5m bars built from 1m.

**Signal at the close of 5m bar i (coin):**
- qv[i] ≥ V × median(qv[i-288 .. i-1]). This is the bar's volume against the median of the previous 24h.
- Bar return c[i]/o[i] − 1 in [R, 8 %].
- Taker-buy share tbq[i]/qv[i] ≥ 0.55.
- Liquidity: sum(qv[i-288 .. i-1]) ≥ 0.5 M USDT.
- Cooldown: 6 h per coin after a signal.
- The pair must be eligible at that time (universe rules in criteria §A.8).

**Grid (12 configurations):**
- V ∈ {5, 10, 20}
- R ∈ {0.5 %, 1.5 %}
- Exit E ∈ {
  - E1: stop 4 %, target 6 %, max 12 h;
  - E2: stop 4 %, arm +3 % → stop to entry, trail 4 %, max 24 h }

**Selection rule (on 2023 only):**
- The config with the highest mean net return per trade, among those with n ≥ 200 in 2023.
- If no config has a mean > 0 on 2023, the family **fails at dev** and is not run on 2024/2025.

**Ranking when several coins signal in the same bar:** highest qv[i]/median first (used by the account simulation).

**Neighbours for the stability gate:** one grid step on V and on R. The exit is held fixed.
