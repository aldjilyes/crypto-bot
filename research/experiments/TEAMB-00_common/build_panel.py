"""Team B: build an hourly panel (UTC hour grid) for all symbols from SYM_5m.npz. Data prep only, no signals.
Output (cache, outside repo): /home/claude/teamb_cache/panel_{field}.npy float32 [n_hours, n_syms], syms.json, hours0.json
Hour row k covers [H0+k*60, H0+(k+1)*60) minutes; the bar closes at H0+(k+1)*60."""
import sys, os, json, numpy as np
sys.path.insert(0, "/home/claude/crypto-bot/research/engine"); import sim
C = "/home/claude/teamb_cache"
H0 = sim.day_min("2022-12-01"); H1 = sim.day_min("2026-12-01"); NH = (H1 - H0) // 60
U = sim.universe(); syms = sorted(s for s in U if os.path.exists(f"{sim.BARS}/{s}_5m.npz"))
F = ["o", "h", "l", "c", "qv", "tbq", "n"]
P = {f: np.full((NH, len(syms)), np.nan, np.float32) for f in F}
for j, s in enumerate(syms):
    z = np.load(f"{sim.BARS}/{s}_5m.npz"); t = z["t"] // 60000
    k = (t - H0) // 60; ok = (k >= 0) & (k < NH)
    if not ok.any(): continue
    k = k[ok]; b = {f: z[f][ok].astype(np.float64) for f in F}
    u, idx = np.unique(k, return_index=True); last = np.r_[idx[1:] - 1, len(k) - 1]
    P["o"][u, j] = b["o"][idx]; P["c"][u, j] = b["c"][last]
    P["h"][u, j] = np.maximum.reduceat(b["h"], idx); P["l"][u, j] = np.minimum.reduceat(b["l"], idx)
    for f in ("qv", "tbq", "n"): P[f][u, j] = np.add.reduceat(b[f], idx)
    if j % 50 == 0: print(j, s, flush=True)
for f in F: np.save(f"{C}/panel_{f}.npy", P[f])
json.dump(dict(syms=syms, H0=H0, NH=int(NH)), open(f"{C}/panel_meta.json", "w"))
print("done", NH, len(syms))
