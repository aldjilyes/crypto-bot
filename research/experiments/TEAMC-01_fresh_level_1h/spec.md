# TEAMC-01 — Fresh 1h support level, first retest (calibration of the Team C level engine vs EXP-022)
Pre-registered 2026-12-17 before any run. Code: run.py + ../TEAMC-00_common/tc.py (DEF parameters unless listed).

Levels: 1h pivot lows, half-width w=3 (low = min of l[g-3..g+3]); usable only from hourly row g+4.
A level is valid ("real support") only if price bounced: a high >= L*1.03 occurs after the pivot with no low < L before it.
Test = first hourly bar after the bounce with low <= L*1.005, within 720 h of the pivot, and after the level is confirmed.
K = number of earlier pivot lows (within 720 h) within ±1 % of L.
Entry (signal at the close of the bar, fill 2 min later via sim):
* TOUCH: test bar closes above L, green, and low >= L*0.99.
* SPRING: test bar low < L*0.99 (but >= L*0.94) and closes above L.
Stop = min(L, lowest low of the test bar) × 0.995; stop distance kept only if 1.5–8 %.
Target = lowest confirmed 1h pivot high (within 720 h) above close×1.005, × 0.995; trade only if target >= 2 × stop distance.
Max hold 72 h. qv24 >= 0.5 M. Per-coin cooldown 24 h. Eligibility per universe.
Grid (4): kind ∈ {touch, spring} × K_min ∈ {0, 2}.
Selection: standard (log header).
