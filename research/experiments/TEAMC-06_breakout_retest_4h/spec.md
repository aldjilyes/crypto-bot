# TEAMC-06 — True breakout = breakout of 4h resistance + retest that holds (resistance turned support)
Pre-registered 2026-12-17 before running. Code run.py + tc.build_breakout.
Resistance: 4h pivot high H (w=3, usable after 4h bar g+3 closes), rejected: a low <= H×0.95 before any high > H.
Breakout: first hourly close > H×1.01 after the rejection, within 1440 h (60 d) of the pivot, after confirmation.
Retest: within N=48 h after the breakout bar, first hourly bar with low <= H×1.01 and close > H, with no close < H×0.995 since the
breakout (a close back under the level = false breakout -> no trade).
* retest: signal at that bar's close. * retest_hold: signal at the first later close above the retest bar's high (within 48 h of breakout, no close < H×0.995).
Stop = min(H, low since retest) × 0.995, distance 1.5–8 %. Target = 3 × stop distance (fixed R multiple; new highs often have no resistance above).
Hold 72 h, qv24 >= 0.5 M, cooldown 24 h.
Grid (4): kind ∈ {retest, retest_hold} × breakout-bar volume filter ∈ {none, >= 2× 168h-mean hourly volume}.
Selection: standard.
