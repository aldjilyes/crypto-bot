# EXP-018 — Buy spot on positive Binance announcements (pre-registered 2026-12-17 17:00, before any price was examined)
**Data:** 3,340 Binance announcement titles and timestamps from Dec 2023 to Dec 2026, from the public Telegram preview (`data_coverage/announcements/binance_tg.csv`). Event types were counted from titles only; no prices were looked at.

**Events (for coins that already trade on Binance spot USDT at the announcement time):**
- **E-MARGIN:** title matches "Will Add … Margin" (146 announcements).
- **E-TAGOFF:** title matches "Remove the Monitoring/Seed Tag" (11). Symbols are those named after "Remove the … Tag for".

**Symbols** are uppercase tokens in the title (in parentheses, or listed) that match the base asset of an eligible USDT pair (v1 §A.8) at that time. Announcements naming more than 8 coins are skipped (bulk notices).

- **Signal:** the announcement minute.
- **Entry:** v1 (2-minute delay). Costs: v1.
- **Exits (2):** E9 (stop 5 %, target 10 %, max 24 h), E1 (stop 4 %, target 6 %, max 12 h).
- **Splits:** dev 2024 (2023 has almost no events), validation 2025, holdout 2026 (once, only if 2024 and 2025 > 0).
- **Selection:** the better exit on 2024 per event type, n ≥ 20 (the frequency gate C3 will fail and is reported).
