# TEAMC-07 — Breakout of daily resistance at the breakout close; volume vs no volume; not after a +5 % run-up
Pre-registered 2026-12-17 before running. Code run.py + tc.build_breakout (kind 'bo').
Resistance: daily pivot high H (w=3), rejected (low <= H×0.90 before any high > H), breakout = first hourly close > H×1.01
within 2160 h (90 d) of the pivot and after confirmation. Signal at the breakout bar close.
Stop = H × 0.98 × 0.995 (just under the broken level), distance 1.5–8 % (wider -> skipped). Target = 3 × stop. Hold 168 h.
qv24 >= 0.5 M, cooldown 24 h.
Grid (4): breakout-bar volume ∈ {any, >= 2× 168h-mean} × user rule "no buy after +5 % in 24 h" ∈ {off, on (24 h return at breakout <= 5 %)}.
Selection: standard.
