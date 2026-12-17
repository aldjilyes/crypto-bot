# TEAMC-09 — Range trading: buy the bottom of an established 4h range, sell at its top
Pre-registered 2026-12-17 before running. Code run.py + tc.py.
Support: 4h pivot low L (w=3) with bounce >= 5 %, first fresh test within 60 d (as TEAMC-02). Resistance R = lowest confirmed 4h pivot
high above the entry close (within 60 d). Range conditions: R has been touched before (KR >= 1 earlier 4h pivot high within ±1 % in 60 d)
and range width R/L − 1 in [6 %, 25 %]. Target = R × 0.995, require >= 1.5 × stop. Stop = min(L, sweep low) × 0.995, 1.5–8 %. Hold 120 h.
qv24 >= 0.5 M, cooldown 24 h.
Grid (4): kind ∈ {touch, reclaim (N=6)} × support strength ∈ {any, K >= 1 (double bottom)}.
Selection: standard.
