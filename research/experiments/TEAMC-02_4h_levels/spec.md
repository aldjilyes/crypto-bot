# TEAMC-02 — 4h support levels (stronger, slower structure)
Pre-registered 2026-12-17 before running. Code run.py + tc.py (DEF unless listed).
Levels: pivot lows on UTC-aligned 4h bars, w=3 (min of ±3 4h bars = ±12 h), usable from the first hourly row after 4h bar g+3 closes.
Real support: bounce high >= L*1.05 before any low < L. Test: first hourly low <= L*1.01 after the bounce, within 1440 h (60 d).
Resistance/targets from 4h pivot highs (w=3), LB 1440 h; target = R×0.995, require >= 2× stop. Stop = min(L, sweep low)×0.995, 1.5–8 %.
Entries: TOUCH (test bar green, closes > L, low >= L×0.99) or RECLAIM (low goes < L×0.99 but >= L×0.94 and an hourly close > L
within N=6 h of the test, signal at that close). K = earlier 4h pivot lows within ±1 % in 60 d.
Hold 72 h, qv24 >= 0.5 M, cooldown 24 h.
Grid (4): kind ∈ {touch, reclaim} × K_min ∈ {0, 1}. Selection: standard.
