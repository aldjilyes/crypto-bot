# TEAMC-26 — Stop beyond the level by ATR, and partial profit at 1R (4h support reclaim)
Pre-registered 2026-12-17 before running. Signals as TEAMC-02 reclaim (4h pivots w=3, bounce 5 %, first test within 60 d, reclaim within 6 h).
Stop distance = (1 − min(L, sweep low)×0.995 / close) + k × ATR24h/close (ATR = mean hourly true range over 24 h); kept if 1.5–8 %.
Target = 4h resistance × 0.995 >= 2 × stop. Hold 72 h, qv24 >= 0.5 M, cooldown 24 h.
Partial: half the position targets 1R, the other half the resistance target (same stop); trade return = mean of the two halves (both via sim).
Grid (4): {k=0.5, full at resistance; k=1.0, full at resistance; k=0, partial 1R + resistance; k=0.5, partial 1R + resistance}.
Selection: standard.
