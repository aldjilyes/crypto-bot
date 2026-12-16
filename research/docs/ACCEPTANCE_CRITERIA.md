# Acceptance criteria and execution model — v1 (FROZEN)
Frozen on 2026-12-16, before any Phase 5 result exists. Git tag: `criteria-v1`.

These criteria are never changed after results are observed. A change requires a new version (v2), and it applies only to hypotheses registered after that change.

## A. Execution model (applied to every simulated trade)
1. **Signal.** Computed on a **closed** bar, using only data up to that bar's close.
2. **Entry.** Fill at the open of the 1m bar that starts **2 minutes** after the signal bar closes (manual-execution delay). Sensitivity run: 5 minutes.
3. **Fees.** 0.10 % per side (no BNB discount). Sensitivity run: 0.075 %.
4. **Spread and slippage.** Charged per side by the coin's past-24h quote volume. Stop exits pay double.

   | 24h quote volume | Spread + slippage per side |
   |---|---|
   | ≥ 50 M | 0.03 % |
   | 10–50 M | 0.05 % |
   | 2–10 M | 0.10 % |
   | 0.5–2 M | 0.25 % |
   | < 0.5 M | 0.50 % |

5. **Stop.** Filled at min(stop, open of the 1m bar that triggers it), then minus slippage.
6. **Target.** Filled only if a 1m high trades **above** the target. If the stop and the target fall in the same 1m bar, the **stop is assumed hit first**.
7. **Account.** 7.00 USDT start, one position at a time, the whole balance per trade, compounding.
   - Quantity is rounded down to the current LOT_SIZE step.
   - The trade is skipped (and logged) if the notional is below the pair's minimum notional (5 USDT where listed).
   - The trade is also skipped if the worst-case loss at the stop, including costs, exceeds **8 %** of the balance (risk budget).
   - Trading stops when the balance cannot meet the minimum notional.
8. **Universe.** All USDT pairs in `historical_universe/` that existed at the signal time, delisted pairs included.
   - Excluded as unsuitable instruments: leveraged tokens and stablecoin/fiat pairs.
   - A pair is used only between its first and last trade day.
   - Pairs flagged REVIEW_CONTINUITY are excluded around their discontinuity (±7 days).

## B. Data splits
- **Development: 2023.** Rules and parameter grids are fixed in `experiments/EXP-*/spec.md` **before** running. Selecting one configuration per hypothesis on 2023 follows a selection rule written in the spec.
- **Walk-forward validation: 2024, then 2025.** The configuration selected on 2023 is run unchanged.
- **Holdout: 2026-01..2026-11.** Opened once, only for strategies that pass B and C. The code, parameters and selection rules are first frozen by git tag. No modification is allowed after viewing it.

## C. Acceptance gates (all must pass on 2024 and 2025, unless stated)
1. Mean net return per trade **> 0** in 2023, in 2024 and in 2025 separately.
2. Pooled 2024+2025: **profit factor ≥ 1.20**, and the bootstrap 95 % confidence interval of mean net return per trade has its **lower bound > 0** (10,000 resamples).
3. **≥ 100 trades per year** at the signal level, before account constraints, in each of 2024 and 2025.
4. **Randomized baseline.** The strategy mean beats the 95th percentile of ≥ 1,000 matched random-entry simulations in each of 2024 and 2025.
   - "Matched" means: same number of entries per month, same coin pool eligible at each time, same exit rules and costs, same regime mix (BTC 72h sign).
   - When k hypothesis families have been run, the percentile threshold becomes 1 − 0.05/k (Bonferroni across families).
5. **Cost stress.** With all costs × 1.5, the pooled 2024+2025 mean is still > 0.
6. **Stability.** At least 70 % of the pre-declared parameter neighbours (one step each way per parameter) have a pooled 2024+2025 mean > 0.
7. **Not driven by outliers.** The pooled mean, excluding the 5 best trades of each year, is still > 0.
8. **Concentration.** No single coin provides > 25 % of total net profit, and no single month provides > 40 %.
9. **7 USDT account**, 2024 and 2025 separately:
   - the balance never falls below the minimum-notional level;
   - maximum drawdown is < 25 %;
   - the number of trades skipped for notional or risk reasons is reported.
10. **Holdout (2026).** Mean net per trade > 0 and PF ≥ 1.10. This is a pass/fail result, reported as is.
11. **Paper trading.** After passing, at least 30 forward paper trades as an operational milestone. This is not proof: forward results continue with confidence intervals before any real capital is considered.

## D. Reporting (every experiment, including failures)
Report for every experiment:
- net return, PF, win rate, expectancy, average R;
- max drawdown, max consecutive losses;
- trade count and skipped trades;
- monthly table, per-coin table, per-regime table (BTC 72h up/down; BTC above/below its 30-day average);
- cost sensitivity;
- baseline percentile;
- bootstrap confidence intervals;
- the number of configurations tested.
