# TEAMC-08 — Daily resistance breakout + retest (role reversal), trend-capturing exits
Pre-registered 2026-12-17 before running. Code run.py + tc.build_breakout.
Resistance: daily pivot high H (w=3), rejected (low <= H×0.90 before any high > H); breakout = first hourly close > H×1.01 within 90 d of the pivot, after confirmation.
Retest within N=168 h of the breakout: hourly low <= H×1.02 and close > H, no close < H×0.995 since breakout (else false breakout, no trade).
retest = signal at that close; retest_hold = signal at the first later close above the retest bar's high (same window/invalidations).
Stop = min(H, low since retest) × 0.995, 1.5–8 %. qv24 >= 0.5 M, cooldown 24 h.
Grid (4): kind ∈ {retest, retest_hold} × exit ∈ {target 3R, hold 168 h; no target, break-even stop after +1R then 10 % trailing stop, hold 504 h}.
Selection: standard.
