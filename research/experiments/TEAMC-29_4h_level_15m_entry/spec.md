# TEAMC-29 — 4h support level, 15-minute entry timing (multi-timeframe: 4h level + 15m rejection/confirmation)
Pre-registered 2026-12-17 before running. 15m panel (tc.use_15m()); levels = pivot lows on 4h bars (16 rows), w=3, bounce 5 %, test
(15m low <= L×1.01) within 60 d (5760 rows); targets = 4h pivot highs (w=3, 60 d) ×0.995 >= 2 × stop; stop = min(L, sweep low)×0.995, 1.5–8 %;
hold 72 h; qv24 >= 0.5 M; cooldown 24 h. N = 24 rows (6 h) after the test.
reclaim: 15m close back above L within 6 h after a sweep below L×0.99 (>= L×0.94). confirm: 15m close above the highest high since the
test bar, with no low below the test-bar low, close > L, within 6 h.
Grid (4): kind ∈ {reclaim, confirm} × qv24 >= {0.5 M, 5 M}. Selection: standard.
