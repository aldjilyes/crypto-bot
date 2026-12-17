# EXP-013 — Fast rebound after a panic flush (pre-registered 2026-12-17 01:40, one fixed configuration)
**Origin:** the user's "hit-and-run" idea.

A descriptive scan of 2023–2025 (5m bars, liquid coins) found:
- After a **rise** of ≥ 3–10 % in 15 minutes, the next 15–240 minutes are negative on average (33–38 % positive), so chasing loses even before costs.
- After a **drop** of ≥ 10 % in 15 minutes, the next 15–60 minutes were strongly positive in 2023 (+2.1 %, 67 % up) and 2024 (+3.6 %, 76 %), but mixed in 2025 (median −0.4 %, 46 % up).

**Because that scan looked at 2023–2025, those years are contaminated for this hypothesis. The decisive test is the 2026 holdout (Jan–Nov).**

**Rule (one configuration, no grid):**
- **Signal at the close of 5m bar i:** c[i]/c[i-3] − 1 ≤ −10 % (15-minute drop), the 15 minutes contiguous; 24h qv ≥ 1 M USDT; the pair eligible (v1 §A.8). Cooldown 60 min per coin.
- **Entry:** v1 (2-minute delay, 1m fills).
- **Exit:** target +4 %, stop −6 %, max hold 60 minutes.
- **Gates:** criteria v1 §C on 2026; 2023–2025 are reported for information.
