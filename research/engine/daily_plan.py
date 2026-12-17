import os, sys, json, numpy as np, pandas as pd, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R, swing
def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); u = pd.Series(np.where(d > 0, d, 0)).ewm(alpha=1 / n, adjust=False).mean(); v = pd.Series(np.where(d < 0, -d, 0)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + u / (v + 1e-12))).values
U = sim.universe(); out = {}
rows = []
for s in sorted(U):
    if not os.path.exists(f"{sim.BARS}/{s}_5m.npz"): continue
    D = swing.daily(s); n = len(D["c"])
    if n < 60: continue
    o, h, l, c, q, day = D["o"], D["h"], D["l"], D["c"], D["qv"], D["day"]; cs = pd.Series(c)
    e20 = cs.ewm(span=20, adjust=False).mean().values; e50 = cs.ewm(span=50, adjust=False).mean().values; r = rsi(c)
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr / c).ewm(alpha=1 / 14, adjust=False).mean().values
    big = pd.Series((h / o - 1 >= 0.20).astype(int)).rolling(30).sum().values
    last = {"A": -99, "B": -99}
    for i in range(55, n):
        if day[i] - day[i - 30] != 30 or big[i] < 3 or q[i] < 1e6: continue
        t = int(day[i] + 1) * 1440
        if not R.eligible(U, s, t): continue
        sigA = c[i] > e20[i] > e50[i] and c[i] <= e20[i] * 1.03; sigB = r[i] < 30 and c[i] > c[i - 1]
        for name, ok in (("A", sigA), ("B", sigB)):
            if ok and day[i] - last[name] >= 3:
                last[name] = day[i]
                rows.append(dict(sym=s, rule=name, t=t, year=dt.datetime.fromtimestamp(t * 60, dt.timezone.utc).year, atr=float(atr[i]), c=float(c[i]), lo3=float(l[i - 2:i + 1].min()), hi30=float(h[i - 29:i + 1].max())))
S = pd.DataFrame(rows); print("signals by rule/year:", S.groupby(["rule", "year"]).size().to_dict(), flush=True)
res = {}
for x in S.itertuples():
    sp1 = float(np.clip(1.5 * x.atr, 0.03, 0.25))
    sp2 = float(np.clip(1 - x.lo3 * 0.97 / x.c, 0.03, 0.25)); tp2 = x.hi30 / x.c - 1
    cfgs = {"X1": dict(stop_pct=sp1, tp_pct=2 * sp1, max_hold_min=4320),
            "X2": dict(stop_pct=sp2, tp_pct=tp2 if tp2 > 0.02 else None, max_hold_min=10080),
            "X3": dict(stop_pct=sp1, arm_pct=sp1, trail_pct=sp1, max_hold_min=10080)}
    for k, g in cfgs.items():
        tr = sim.simulate_exit(x.sym, x.t, **g)
        if tr: res.setdefault((x.rule, k, x.year), []).append((sim.net(tr, x.sym)[0], tr["exit"] / tr["entry"] - 1, x.sym, tr["entry_min"]))
summ = {}
for (rule, k, y), v in sorted(res.items()):
    a = np.array([z[0] for z in v]); g = np.array([z[1] for z in v]); M = sim.metrics(a)
    summ[f"{rule}|{k}|{y}"] = dict(n=M["n"], gross=round(g.mean() * 100, 2), net=M["mean_pct"], win=M["win_pct"], pf=M["pf"], ci=M["ci95_mean_pct"], ex_top5=M["mean_ex_top5_pct"])
    print(rule, k, y, summ[f"{rule}|{k}|{y}"], flush=True)
json.dump(summ, open("research/experiments/EXP-020_daily_ta_active_coins/results.json", "w"), indent=1, default=str)
