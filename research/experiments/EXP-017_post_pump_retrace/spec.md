# EXP-017 — Buy after a pump has fully faded (pre-registered 2026-12-17 16:20, before any run)
**Motivation:** the pump persistence study (DECISIONS 2026-12-17 16:10) found that 65–75 % of +15 %/4h pumps end below their price 24 h later. Hypothesis: once a pump has fully retraced to its pre-pump level, sellers are exhausted, and the attention or interest left from the pump gives a rebound.

**Partial contamination:** that study looked at forward returns after the pump peak in 2023–2026, not after a full retrace. 2023 is used as dev. 2024/2025 validate. **2026 is decisive.**

- **Pump at hour p:** c[p]/c[p-4] − 1 ≥ 15 %; base = c[p-4]; 24h qv ≥ 1 M USDT.
- **Entry signal:** the first hour i in p+1 .. p+72 with c[i] ≤ base × (1 + B) **and** c[i] > o[i] (a green hour at or near the pre-pump level). One entry per pump; cooldown 72 h per coin.
- **Grid (4 configurations):**
  - B ∈ {0 %, 5 %}
  - Exit ∈ {E9 (stop 5 %, target 10 %, 24 h), E1 (stop 4 %, target 6 %, 12 h)}
- **Selection:** highest 2023 mean, n ≥ 100. 2024/2025 unchanged. 2026 once, if both > 0.
