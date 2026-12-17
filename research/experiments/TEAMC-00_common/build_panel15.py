"""Team C data prep: 15-minute UTC panel from SYM_5m.npz (o,h,l,c,qv). Same symbol list and H0 as the hourly panel.
Row k covers [H0+15k, H0+15(k+1)) minutes. Output /home/claude/teamc_cache/m15/panel_{f}.npy float32, layout [symbol, row] (transposed)."""
import sys, os, json, numpy as np
sys.path.insert(0, "/home/claude/crypto-bot/research/engine"); import sim
C = "/home/claude/teamc_cache"; meta = json.load(open(f"{C}/panel_meta.json")); syms = meta["syms"]; H0 = meta["H0"]; NR = meta["NH"] * 4
os.makedirs(f"{C}/m15", exist_ok=True); F = ["o", "h", "l", "c", "qv"]
P = {f: np.lib.format.open_memmap(f"{C}/m15/panel_{f}.npy", mode="w+", dtype=np.float32, shape=(len(syms), NR)) for f in F}
for j, s in enumerate(syms):
    col = {f: np.full(NR, np.nan, np.float32) for f in F}
    z = np.load(f"{sim.BARS}/{s}_5m.npz"); t = z["t"] // 60000; k = (t - H0) // 15; ok = (k >= 0) & (k < NR)
    if ok.any():
        k = k[ok]; b = {f: z[f][ok].astype(np.float64) for f in F}; u, idx = np.unique(k, return_index=True); last = np.r_[idx[1:] - 1, len(k) - 1]
        col["o"][u] = b["o"][idx]; col["c"][u] = b["c"][last]; col["h"][u] = np.maximum.reduceat(b["h"], idx)
        col["l"][u] = np.minimum.reduceat(b["l"], idx); col["qv"][u] = np.add.reduceat(b["qv"], idx)
    for f in F: P[f][j] = col[f]
    if j % 100 == 0: print(j, s, flush=True)
for f in F: P[f].flush()
json.dump(dict(syms=syms, H0=H0, NH=int(NR), barmin=15), open(f"{C}/m15/panel_meta.json", "w")); print("done", NR)
