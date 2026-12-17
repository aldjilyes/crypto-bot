# TEAMC-03 — Daily support levels with 1h entry (multi-timeframe: daily level + hourly rejection)
Pre-registered 2026-12-17 before running. Code run.py + tc.py (DEF unless listed).
Levels: pivot lows on UTC daily bars, w=3 (lowest of ±3 days), usable only after daily bar g+3 has closed.
Real support: bounce high >= L*1.10 before any low < L. Test: first hourly low <= L*1.01 after the bounce, within 2160 h (90 d).
Targets: daily pivot highs (w=3), LB 2160 h, target = lowest above close×1.005, ×0.995; require >= 2× stop. Stop = min(L, sweep low)×0.995, 1.5–8 %.
Max hold 168 h (daily structure). qv24 >= 0.5 M, cooldown 24 h. N=12.
Grid (4): kind ∈ {touch, spring, reclaim (close > L within 12 h after a sweep below L×0.99, sweep >= L×0.94), confirm (within 12 h:
hourly close above the max high since the test bar, no new low below the test-bar low, close > L)}. K_min = 0.
Selection: standard.
