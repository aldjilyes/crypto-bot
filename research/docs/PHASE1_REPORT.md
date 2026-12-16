# Phase 1 Report — Audit, Data Availability, Research Architecture
Date: 2026-12-16. Status: **awaiting user review. No strategy optimisation has started.**

## 0. Scope and approved amendments
The plan was approved on 2026-12-16 with five mandatory amendments. They are recorded in `DECISIONS.md`:
1. Historical universe integrity.
2. aggTrades limits.
3. 2026 holdout protection.
4. Realistic 7 USDT execution.
5. Paper trading as an operational milestone only.

## 1. Audit of Wake v2 and dead6

### 1.1 What exists
- **Rule definitions.** Frozen in `audit/RULES_FROZEN_snapshot.md` and the live port `audit/scan_live_v2_snapshot.py`.
  - Signal on a closed 1h candle: w = 2-candle quote volume / mean quote volume of candles i−168..i−3, with w ≥ 10.
  - 3-candle return between +1 % and +25 %.
  - Taker-buy ratio ≥ 0.5.
  - 24 h cooldown per coin.
- **Exit v2.**
  - Stop −4 %.
  - At +3 % the stop moves to entry, then trails 4 % below the peak.
  - Maximum hold 48 h.
- **dead6.** Exit after 6 candles if the high never reached entry +1 %.
- **Historical reruns.** `round5_review_snapshot.md` holds them; the code is `audit/wake_v2_review_gapfix.py` (copy of `review.py`).
- **Not reproducible.** The original backtest that reported "7 → 10.7 (2025), 7 → 11.7 (2026), PF 1.42/1.32" and the dead6 comparison was run in an earlier session. Its code and trade logs are **not available**, so the claim cannot be reproduced. **Status: unverified.**

### 1.2 Findings (with evidence)

| # | Issue | Type | Evidence / impact |
|---|---|---|---|
| A1 | Stop filled at the stop price even when the candle opens below it (gap through the stop, including a raised trailing stop) | Unrealistic fill | Rerun on ~130 liquid coins, BNB costs, next-open entry. 2025: n = 520, **+0.01 % → −0.60 %** per trade, PF 1.00 → 0.72, t = −2.8. 2024: n = 551, **−0.21 % → −0.63 %**, PF 0.89 → 0.70, t = −2.9. |
| A2 | Original 39-coin universe chosen after looking at performance; it contains coins already dead or delisted (EOS, BLZ, BNX, OMNI) | Selection / survivorship bias | On the broader universe the edge disappears (2025 +0.01 %, 2024 −0.21 % even before A1). |
| A3 | Most of the profit came from the top 5 trades | Fragility | Excluding the top 5 trades gives a mean of −0.42 % (2025) and −0.54 % (2024). |
| A4 | Hourly bars cannot order the high and low inside the candle | Intrabar ambiguity | 1-minute re-simulation of the related trailing-stop rules (P7, P8) turned hourly +0.85 / +1.22 % into −0.38 / −0.05 % per trade. |
| A5 | Costs: 0.2 % round-trip + 0.05 % on stops; no spread model per coin | Missing costs | Zero cost +0.23 %, BNB cost +0.01 %, older cost −0.12 % (2025). The edge is smaller than the costs. |
| A6 | Account sim: no quantity/notional rounding; can re-enter in the same hour as an exit; stops trading below 5 USDT | 7 USDT realism | With 36 % win rate and −3.3 % average loss, accounts hit 4.8 USDT in both years (DD 53–59 %). |
| A7 | Many configurations tested on the same years (1,330 Wake+TA configs; 85 positive in both years vs ~70 expected by chance) | Multiple testing | No correction was applied. Top-10 configs chosen on 2025 averaged −0.10 % in 2024. |
| A8 | Dev/validation used 2024–2025 only; 2026 was also viewed for many families | Holdout contamination | There is **no untouched 2026 data** for previously studied families. 2026 can only serve as a holdout for **new** pre-registered hypotheses. |
| A9 | No documented Sharia review per coin (only rule-based exclusions) | Compliance | Needs a manual registry (Phase 2). |
| A10 | Look-ahead check | OK | Volume base excludes candles i−1..i; liquidity median uses past and current closed candles only; entry is next open. No look-ahead found. |
| A11 | Live paper (P1–P3, frozen 13 Dec) | — | 0 trades since freeze; universe contains dead symbols. |

**Verdict:**
- **Wake v2 is rejected.** After realistic gap fills it is negative in both years with t ≈ −2.8.
- **dead6 is unverified.** No reproducible evidence exists, and it is an exit tweak on top of a rejected entry.
- Both stay preserved in `audit/` for the record.

## 2. Historical data availability (inspected 2026-12-16)

| Dataset | What we have | Gap |
|---|---|---|
| Hourly OHLCV (+ quote volume, taker-buy quote) | 490 symbols in sandbox, from 2024-01 (none earlier). 1,015 missing candles in total (SUPER 720, STRAX 197); 0 duplicates; 0 invalid OHLC. See `data_reports/coverage_hourly_2026-12-16.csv` | **No 2023.** Only 25 delisted/stale symbols are included. |
| 1m OHLCV | 2,511 short windows around past trades (331 symbols) | **No continuous 1m history.** |
| 15m | 45 symbols | Partial. |
| 5m | none | Missing. |
| Number of trades, taker-buy base volume | In the Binance kline archives, but not stored in our hourly files | Must re-download. |
| aggTrades | Available in the archive (example: FETUSDT 2025-06 = 15 MB zipped) | Too large for a full history (~190 GB for ~400 symbols × 48 months). Use for sampled studies only. |
| Historical bid/ask spread | **Not available** in public spot archives | Spread must be estimated with a conservative proxy. |
| Historical order-book depth | **Not available** | Not reconstructable (Amendment 2). |
| Exchange filters | Current only (exchangeInfo: PRICE_FILTER, LOT_SIZE, NOTIONAL, …) | Historical filter changes are unknown. Use current filters and flag the uncertainty. |
| Historical symbol list | exchangeInfo lists **542 TRADING + 258 BREAK** (halted/delisted) USDT pairs. data.binance.vision still serves archives for delisted pairs (checked: LUNA, SRM, HNT, BTS, GLMR → HTTP 200) | Pairs removed from exchangeInfo entirely cannot be enumerated: the S3 bucket listing host is blocked here. This is a known residual survivorship risk, to be documented. |

**Size estimate:** 1m klines average about 1.2 MB per symbol-month zipped, so roughly 20–25 GB for ~400 symbols over 2023-01 → 2026-11. That is feasible in GitHub Actions, but not in the git repo itself.

## 3. Research architecture

```
research/
  docs/          PHASE reports, DECISIONS.md, ACCEPTANCE_CRITERIA.md (frozen, git-tagged)
  registry/      halal_registry.csv  (symbol, project, status, source, review_date, reason)
  universe/      symbol_history.csv  (symbol, first_candle, last_candle, status, in_registry)
  pipeline/      download (incremental, checksum-verified), validate, build 5m/15m/1h from 1m
  data_reports/  coverage + integrity reports per dataset version
  engine/        execution simulator + metrics + randomized baselines (unit-tested)
  experiments/   EXP-NNN/ spec.md (pre-registered) params.json code results/ trades.csv
  approved/      only strategies that passed every gate
  audit/         preserved historical work
```

- **Data storage.**
  - Raw zips are never committed.
  - Processed per-symbol files are published as versioned **GitHub Release assets**, with a checksum manifest in git.
  - Reason: the sandbox is temporary, and the repo has size limits.
- **Compute.** Downloads and long backtests run in GitHub Actions. The repo is public, so minutes are free; each job can run up to 6 h.
- **Execution engine.**
  - Fill at the open of the bar after the signal, plus a configurable delay.
  - Stop fill = min(stop, bar open), then slippage.
  - Fees 0.1 % per side (0.075 % with BNB as a sensitivity case).
  - Spread and slippage come from a per-symbol liquidity proxy.
  - LOT_SIZE / NOTIONAL rounding is applied, and a trade is skipped if it can't meet the minimum or the risk budget (Amendment 4).
  - Exits are resolved on 1m bars; where order inside a bar is still ambiguous, assume the stop was hit first.
- **Baselines.** At least 1,000 randomized runs with the same entry count per month, the same coins pool, the same exits and the same regime mix. Report the strategy's percentile against them.
- **Statistics.**
  - Bootstrap confidence intervals.
  - Results per month, per coin, per regime.
  - Cost-sensitivity grid.
  - Parameter-neighbourhood stability.
  - Multiple-testing control: total configs counted per family, with randomized-baseline and deflated thresholds.

## 4. Prioritized implementation plan

| Phase | Work | Output | Gate |
|---|---|---|---|
| 2 | Symbol history (TRADING + BREAK + archive dates) and a **draft** halal registry (all `pending`; Claude pre-fills category/reason from CoinGecko; user approves) | `universe/`, `registry/` | User approves the registry |
| 3 | 1m pipeline 2023-01 → 2026-11 for approved symbols, incl. delisted; validation; derived 5m/15m/1h | Release v1 + integrity report | Coverage report reviewed |
| 4 | Execution engine + unit tests + randomized baseline; freeze acceptance criteria (git tag) | `engine/`, tag `criteria-v1` | User approves |
| 5 | Pre-register H1–H7 (fixed small grids). Dev 2023 → walk-forward 2024, 2025. Every result recorded, failures included | `experiments/EXP-*` | Only pre-registered survivors move on |
| 6 | Freeze code, params and selection rules (tag) → single 2026 holdout run | Holdout report | No changes after viewing |
| 7 | Forward paper trading on GitHub; 30 trades = operational milestone; uncertainty reported continuously | Live log | Never auto-approves real capital |

## 5. Known limitations (stated in advance)
- No historical spread or order book.
- Historical exchange filters are unknown.
- Pairs fully removed from exchangeInfo cannot be enumerated.
- 7 USDT with a 5 USDT minimum leaves very little room: any drawdown above ~28 % halts trading.
- All earlier families have contaminated 2024–2026 data.
