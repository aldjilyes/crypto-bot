"""Coin-adaptive stops (user request): stop = k x the coin's own 1h ATR % at entry, target = R x stop. Same 'active coins' entries."""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim
def entries(y, N=6000):
    z = np.load(f"/home/claude/bd/ta/{y}.npz"); f = list(z["feat"])
    d = pd.DataFrame(dict(sym=z["sym"], day=z["hour"] // 24, hour=z["hour"], g=z["G"], atr=z["F"][:, f.index("atr_pct")]))
    cd = d.groupby(["sym", "day"]).g.max().reset_index().sort_values(["sym", "day"]); cd["big"] = (cd.g >= .2).astype(int)
    cd["big30"] = cd.groupby("sym").big.transform(lambda s: s.shift(1).rolling(30, min_periods=1).sum())
    d = d.merge(cd[["sym", "day", "big30"]], on=["sym", "day"]); d = d[(d.big30 >= 3) & (d.atr > 0)]
    return d.sample(min(N, len(d)), random_state=1)
GRID = [(k, R) for k in (2, 4, 6) for R in (1, 2, 3)]
res = {}
for y in (2024, 2025, 2026):
    E = entries(y); acc = {g: [] for g in GRID}; stops = []
    for r in E.itertuples():
        for k, Rm in GRID:
            sp = float(np.clip(k * r.atr, 0.01, 0.30)); tr = sim.simulate_exit(r.sym, int(r.hour + 1) * 60, stop_pct=sp, tp_pct=sp * Rm, max_hold_min=1440)
            if tr: acc[(k, Rm)].append(sim.net(tr, r.sym)[0])
        stops.append(r.atr)
    print(y, "median 1h ATR of entries %.2f%%" % (np.median(stops) * 100))
    for g in GRID:
        v = np.array(acc[g]); res.setdefault(f"stop={g[0]}xATR,target={g[1]}R", {})[y] = (len(v), round(v.mean() * 100, 3), round((v > 0).mean() * 100, 1))
for k, v in res.items(): print(k, v)
json.dump(res, open("research/experiments/TA-STUDY_2024_2026/active_atr_stops.json", "w"), indent=1)
