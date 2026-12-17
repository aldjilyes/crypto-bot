"""Stop/target study on the 'active coins' plan (user-directed 2026-12-17): random entry hours on coins that had >= 3 days with a
>= +20 % move (within 24 h) in the previous 30 completed days. Same entries for every exit setting; v1 costs; 1m fills."""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim
N = int(os.environ.get("N", 12000))
GRID = [dict(stop_pct=s, tp_pct=t, max_hold_min=h) for s in (0.03, 0.05, 0.08, 0.12) for t in (0.05, 0.10, 0.20, 0.30) for h in (1440, 4320)]
GRID += [dict(stop_pct=s, arm_pct=a, trail_pct=tr, max_hold_min=4320) for s in (0.05, 0.08) for a, tr in ((0.05, 0.05), (0.10, 0.08), (0.10, 0.15))]
def entries(y):
    z = np.load(f"/home/claude/bd/ta/{y}.npz"); d = pd.DataFrame(dict(sym=z["sym"], day=z["hour"] // 24, hour=z["hour"], g=z["G"]))
    cd = d.groupby(["sym", "day"]).g.max().reset_index().sort_values(["sym", "day"]); cd["big"] = (cd.g >= .2).astype(int)
    cd["big30"] = cd.groupby("sym").big.transform(lambda s: s.shift(1).rolling(30, min_periods=1).sum())
    d = d.merge(cd[["sym", "day", "big30"]], on=["sym", "day"]); d = d[d.big30 >= 3]
    return d.sample(min(N, len(d)), random_state=1)
res = {}
for y in (2024, 2025, 2026):
    E = entries(y); rows = {i: [] for i in range(len(GRID))}
    for r in E.itertuples():
        for i, g in enumerate(GRID):
            tr = sim.simulate_exit(r.sym, int(r.hour + 1) * 60, **g)
            if tr: rows[i].append(sim.net(tr, r.sym)[0])
    for i, g in enumerate(GRID):
        v = np.array(rows[i]); k = json.dumps(g); res.setdefault(k, {})[y] = (len(v), round(v.mean() * 100, 3), round((v > 0).mean() * 100, 1))
    print(y, "entries", len(E), flush=True)
out = sorted(res.items(), key=lambda kv: -min(x[1] for x in kv[1].values()))
for k, v in out[:12]: print(k, v)
print("...worst:"); [print(k, v) for k, v in out[-3:]]
json.dump(res, open("research/experiments/TA-STUDY_2024_2026/active_stops.json", "w"), indent=1)
