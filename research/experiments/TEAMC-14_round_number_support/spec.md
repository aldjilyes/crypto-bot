# TEAMC-14 — Supports at round numbers
Pre-registered 2026-12-17 before running. Support level as TEAMC-02 (4h pivots, w=3, bounce 5 %, first test within 60 d, target 4h
resistance >= 2× stop, stop 1.5–8 %, hold 72 h, N=6, cooldown 24 h, qv24 >= 0.5 M), kept only if L is within ±0.5 % of a round
price: mantissa (L / 10^floor(log10 L)) near one of 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10.
Grid (4): kind ∈ {touch, reclaim} × level timeframe ∈ {4h (as above), 1h (w=3, bounce 3 %, tol 0.5 %, 30 d, 1h resistance)}.
Selection: standard.
