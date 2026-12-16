# EXP-003 — H3 Breakout followed by pullback (pre-registered 2026-12-17, before any run)
Criteria: v1. 1h bars built from 5m. Designed for larger moves, given the EXP-001/002 cost lesson.

- **Breakout at hour b:**
  - c[b] > max high of hours b-72 .. b-1 (level L = that max);
  - qv[b] ≥ 2 × mean qv of hours b-24 .. b-1;
  - 24h qv ≥ 1 M USDT.
- **Entry signal at the first hour i in b+1 .. b+24:**
  - l[i] ≤ L × (1 + P) (a pullback to the level);
  - c[i] > L (it holds);
  - c[i] < L × 1.05.
  - One entry per breakout; cooldown 72 h per coin.
- **Grid (4 configurations):**
  - P ∈ {0.5 %, 1.5 %}
  - Exit ∈ {
    - E3: stop 6 %, target 15 %, max 72 h;
    - E4: stop 6 %, arm +6 % → entry, trail 8 %, max 72 h }
- **Selection:** highest 2023 mean net per trade with n ≥ 50. The family fails if none is > 0.
- **Ranking:** qv ratio at the breakout.
- **Neighbours:** P one step each way; the breakout volume multiple 1.5 / 3.
