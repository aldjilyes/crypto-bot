"""Add coin-history features (past-only) to the TA study and re-validate across years.
For each sample (coin, hour t): uses only outcomes already known at t (a label becomes known 24 h after its own hour).
Features: past 30d / 90d hit rate of the +5/-3 label, past 30d share of hours with a +5 % move within 24 h,
number of +5 % coin-days in the past 30 d, coin age in days."""
import csv, numpy as np, pandas as pd, sys, datetime as dt
from sklearn.ensemble import HistGradientBoostingClassifier
first = {r["symbol"]: dt.date.fromisoformat(r["first_trade_day"]) for r in csv.DictReader(open("historical_universe/usdt_pairs_history.csv")) if r["first_trade_day"]}
def hist_feats(sym, hour, Y, G):
    out = np.full((len(Y), 5), np.nan, np.float32)
    df = pd.DataFrame(dict(sym=sym, hour=hour, y=Y.astype(float), g=(G >= 0.05).astype(float), i=np.arange(len(Y))))
    for s, d in df.groupby("sym", sort=False):
        d = d.sort_values("hour"); h = d.hour.values; known = h + 24          # outcome known 24h later
        cy = np.r_[0, np.cumsum(d.y.values)]; cg = np.r_[0, np.cumsum(d.g.values)]
        dayg = d.assign(day=h // 24).groupby("day").g.max(); dd = dayg.index.values; cdg = np.r_[0, np.cumsum(dayg.values)]
        for k, (W, col) in enumerate(((720, 0), (2160, 1))):
            a = np.searchsorted(known, h - W, side="right"); b = np.searchsorted(known, h, side="right"); n = b - a
            out[d.i.values, col] = np.where(n >= 48, (cy[b] - cy[a]) / np.maximum(n, 1), np.nan)
            if k == 0:
                out[d.i.values, 2] = np.where(n >= 48, (cg[b] - cg[a]) / np.maximum(n, 1), np.nan)
        a = np.searchsorted(dd, h // 24 - 30, side="left"); b = np.searchsorted(dd, h // 24 - 1, side="right")   # completed days only
        out[d.i.values, 3] = cdg[b] - cdg[a]
        f0 = first.get(s); out[d.i.values, 4] = (h // 24 - (f0 - dt.date(1970, 1, 1)).days) if f0 else np.nan
    return out
def load(y):
    z = np.load(f"/home/claude/bd/ta/{y}.npz"); F = z["F"]; Hf = hist_feats(z["sym"], z["hour"], z["Y"], z["G"])
    X = np.nan_to_num(np.hstack([F, Hf]), nan=-1, posinf=0, neginf=0); return X, z["Y"], z["hour"], list(z["feat"]) + ["hit30", "hit90", "move5_share30", "move5_days30", "age_days"]
D = {y: load(y) for y in (2024, 2025, 2026)}
feat = D[2026][3]
X, Y, H, _ = D[2026]
for j in range(len(feat) - 5, len(feat)):
    q = np.quantile(X[:, j], np.linspace(0, 1, 11)); b = np.clip(np.searchsorted(q[1:-1], X[:, j], side="right"), 0, 9)
    print("%-14s deciles hit%%: %s" % (feat[j], [round(Y[b == k].mean() * 100, 1) if (b == k).any() else None for k in range(10)]))
for tr_y in (2026, 2025):
    X, Y, H, _ = D[tr_y]; idx = np.random.default_rng(0).choice(len(Y), min(1_200_000, len(Y)), replace=False)
    m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=500, random_state=0).fit(X[idx], Y[idx])
    for te_y in (2024, 2025, 2026):
        if te_y == tr_y: continue
        X2, Y2, H2, _ = D[te_y]; p = m.predict_proba(X2)[:, 1]
        for q in (0.999, 0.99, 0.95):
            s = p >= np.quantile(p, q); d = pd.DataFrame(dict(day=H2[s] // 24, hour=H2[s], y=Y2[s])); f1 = d.sort_values("hour").groupby("day").head(1)
            print(f"train {tr_y} -> test {te_y} top {100*(1-q):.1f}%: n {s.sum()} hit {Y2[s].mean()*100:.1f}% | first-per-day hit {f1.y.mean()*100:.0f}% (n {len(f1)})")
