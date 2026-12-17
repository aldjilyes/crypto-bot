# Criteria v2 — cost model update (registered 2026-12-17 11:00, before any v2 run)
The **only** change from v1 is §A.4 (spread + slippage per side). It applies only to hypotheses registered from now on. All gates are unchanged.

**Evidence:**
- `data_coverage/spreads/` holds 10 hourly snapshots of every TRADING USDT pair (5,420 rows, 2026-12-16/17).
- For a 7–37 USDT market order, the cost per side is about the half-spread.
- v2 uses the **90th percentile** of the observed half-spread per tier, rounded up, so that cost is conservative relative to a typical fill.

| 24h quote volume | v1 per side | observed half-spread, median / p90 | **v2 per side** |
|---|---|---|---|
| ≥ 50 M | 0.03 % | 0.003 / 0.016 % | **0.02 %** |
| 10–50 M | 0.05 % | 0.013 / 0.061 % | **0.06 %** |
| 2–10 M | 0.10 % | 0.035 / 0.142 % | **0.15 %** |
| 0.5–2 M | 0.25 % | 0.065 / 0.218 % | **0.22 %** |
| < 0.5 M | 0.50 % | 0.103 / 0.242 % | **0.30 %** |

- Stops still pay **double**.
- Fees are unchanged (0.10 % per side).

**Caveat:** the snapshots come from two calm days. If the hourly log over the coming weeks shows wider spreads, a v3 must be registered; v2 results would then be reported under both models.
