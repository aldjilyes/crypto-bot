# TEAMC-28 — Intraday 15-minute support levels
Pre-registered 2026-12-17 before running. Panel: 15-minute UTC bars built from SYM_5m.npz (TEAMC-00_common/build_panel15.py); tc.use_15m().
Levels: 15m pivot lows w=4 (lowest of ±1 h), usable after 15m bar g+4 closes. Bounce >= 2 % before any low < L. Test = first 15m bar with
low <= L×1.004 after the bounce, within 384 rows (4 days). Target = lowest confirmed 15m pivot high (w=4, within 4 d) above close×1.005,
×0.995, >= 2 × stop. Stop = min(L, test low)×0.997, distance 1.0–5 %. Hold 24 h. Cooldown 24 h per coin.
TOUCH: test bar green, closes > L, low >= L×0.995. SPRING: test-bar low < L×0.995 (>= L×0.97) and close > L.
Grid (4): kind ∈ {touch, spring} × qv24 >= {2 M, 10 M}. Selection: standard.
