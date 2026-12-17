# Team B — shared conventions (pre-registered 2026-12-17, before any Team B result)

Team B worked independently: no EXP-* results and no DECISIONS.md were read before these specs were written.
(Only the folder names of EXP-* and the signal code in engine/run_exp.py were visible, because the engine helpers had to be read.)

* Data: hourly panel built from SYM_5m.npz (build_panel.py), UTC hour grid. A signal on hour row k is
  computed from rows <= k only and is timestamped at that bar's close (minute H0+(k+1)*60).
* Fills / costs: `sim.simulate_exit` (2-minute delay, 1m bars) and `sim.net` (0.10 % fee/side, volume-tiered
  slippage, stops pay double). Nothing in the engine is modified.
* Eligibility: `sim.universe()` + `run_exp.eligible` at signal time; leveraged tokens and stable/fiat excluded by the engine.
* qv24 = sum of the 24 closed hourly quote volumes up to and including the signal bar.
* Listing age = signal minute − universe start (first trade day).
* Market median return = median over eligible coins with qv24 >= 1 M USDT (BTC included).
* "Top-1": when a rule ranks coins, only the best-ranked coin per signal time becomes a trade (one position account).
* Per-coin cooldown where stated; otherwise none.
* Gross return = exit/entry − 1 from simulate_exit; net = sim.net.
* Account: sim.account(start=7) and sim.account(start=37) (one position, whole balance, compounding, risk budget);
  sim.account_multi(start=37, slots=5) reported for information only.
* Selection rule (all hypotheses): on 2023, among the ≤4 configs with n >= 100, pick the highest mean net per trade.
  The hypothesis passes dev only if that mean is > 0. Ties → fewer parameters/closer to first-listed config.
  Only the selected config is run unchanged on 2024 and 2025. 2026 only if 2023, 2024, 2025 all > 0 mean net,
  and then after a frozen spec addendum.
* Stops are kept <= 6 % so the 8 % risk budget (stop + 2 fees + 3 × slip) is normally not binding except for
  <0.5 M-volume coins (all Team B rules require qv24 >= 2 M anyway).
* Not available / not tested: delisting announcements, listing announcements, news, order book depth, funding rates.
  Any "post-delisting-announcement" hypothesis is therefore impossible with this data.
