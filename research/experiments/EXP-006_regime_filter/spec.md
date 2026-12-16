# EXP-006 — Market-regime filter on H3/H4 (pre-registered 2026-12-17 00:40, before any run)
**Contamination note:** H3 and H4 were already run on 2023 (EXP-003/004). This experiment uses a **subset** of those signals, so 2023 is **not** independent here. The decision rests on **2024 and 2025** (and on 2026 only if those pass). 2023 is reported for information.

- **Regime (known at the entry time):** BTCUSDT's last closed daily close is above the mean of the 30 daily closes before it.
- **Configurations (3, fixed; no grid):**
  - R1: H3, P = 0.5 %, exit E3, regime = up
  - R2: H3, P = 1.5 %, exit E3, regime = up
  - R3: H4, M = 40 %, exit E3, regime = up
- **Gates:** criteria v1 §C on 2024 and 2025, run regardless of the 2023 sign (2023 is contaminated).
