# EXP-002 — H2 Consolidation breakout (pre-registered 2026-12-16, before any run)
Criteria: ACCEPTANCE_CRITERIA v1. Timeframe: 1h bars built from 5m (hour-aligned, UTC).

**Signal at the close of 1h bar i:**
- Prior range: (max high − min low) of bars i-24 .. i-1, divided by c[i-1], ≤ W.
- Breakout: c[i] > max high of bars i-24 .. i-1.
- Volume: qv[i] ≥ M × mean qv of bars i-24 .. i-1.
- Bar return c[i]/o[i] − 1 ≤ 8 % (no chasing).
- Liquidity: 24h qv ≥ 0.5 M USDT.
- Cooldown: 24 h per coin.

**Grid (8 configurations):**
- W ∈ {6 %, 10 %}
- M ∈ {2, 4}
- Exit E ∈ {E1, E2} (as in EXP-001)

**Selection rule:** the same as EXP-001, with n ≥ 100 in 2023.

**Ranking:** qv[i] / prior mean.

**Neighbours:** one grid step on W and on M.
