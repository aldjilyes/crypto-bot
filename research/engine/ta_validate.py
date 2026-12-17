import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
def load(y):
    z = np.load(f"/home/claude/bd/ta/{y}.npz"); F = np.nan_to_num(z["F"], nan=0, posinf=0, neginf=0); return F, z["Y"], z["G"], z["hour"], z["sym"], list(z["feat"])
F6, Y6, G6, H6, S6, feat = load(2026)
# frozen rule R1
for y in (2025, 2024):
    F, Y, G, H, S, _ = load(y); m = (F[:, feat.index("atr_pct")] > 0.023) & (F[:, feat.index("btc_r24")] <= -0.068)
    d = pd.DataFrame(dict(day=H[m] // 24, hour=H[m], y=Y[m])); f1 = d.sort_values("hour").groupby("day").head(1)
    print(f"R1 {y}: signals {m.sum()} hit {Y[m].mean()*100:.1f}% days {d.day.nunique()} | first-per-day n {len(f1)} hit {f1.y.mean()*100:.0f}%")
rng = np.random.default_rng(0); idx = rng.choice(len(Y6), min(1_200_000, len(Y6)), replace=False)
m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=500, random_state=0).fit(F6[idx], Y6[idx])
for y in (2026, 2025, 2024):
    F, Y, G, H, S, _ = load(y); p = m.predict_proba(F)[:, 1]
    for q in (0.999, 0.99, 0.95):
        thr = np.quantile(p, q); s = p >= thr; d = pd.DataFrame(dict(day=H[s] // 24, hour=H[s], y=Y[s]))
        f1 = d.sort_values("hour").groupby("day").head(1)
        print(f"GBM(train 2026) on {y}{' (in-sample)' if y==2026 else ''} top {100*(1-q):.1f}%: n {s.sum()} hit {Y[s].mean()*100:.1f}% days {d.day.nunique()} | first-per-day hit {f1.y.mean()*100:.0f}% (n {len(f1)})")
