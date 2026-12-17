# EXP-019 — Spot entries from futures positioning (pre-registered 2026-12-17 17:30, before the metrics data was downloaded or seen)
**Data:** Binance USD-M 5-minute metrics: open interest (OI), top-trader account and position long/short ratios, global account long/short ratio, taker long/short volume ratio. Coverage: the 150 highest-volume perps in 2023 (dev). 2024–2025 are downloaded only if dev passes. We **buy spot only**.

**A — Crowded shorts turning (squeeze).** At the close of 5m bar i:
- global_ls ≤ its 10th percentile over the previous 7 days (2,016 bars);
- OI[i] / OI[i-48] − 1 ≥ X (OI grew over 4 h);
- spot c[i]/c[i-12] − 1 ≥ +1 % (price turning up over 1 h);
- spot 24h qv ≥ 1 M.
- Cooldown 24 h per coin.
- **Grid:** X ∈ {5 %, 10 %} × exit ∈ {E9, E1}.

**B — Top traders vs crowd divergence.** At the close of 5m bar i:
- top_pos_ls[i] / top_pos_ls[i-48] − 1 ≥ Y (top traders adding longs over 4 h);
- global_ls[i] / global_ls[i-48] − 1 ≤ −5 % (crowd adding shorts);
- spot 24h qv ≥ 1 M.
- Cooldown 24 h.
- **Grid:** Y ∈ {10 %, 20 %} × exit ∈ {E9, E1}.

**Common:**
- The metrics timestamp (`create_time`) is treated as the close of the 5m interval, and the signal uses only rows ≤ the signal minute.
- Entry and costs follow v1.
- **Selection per family:** highest 2023 mean, n ≥ 100. 2024/2025 unchanged; then the 2026 holdout if both are > 0.
