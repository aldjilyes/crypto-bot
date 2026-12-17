import os, sys, json, numpy as np, pandas as pd, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R, swing
U = sim.universe(); syms = [s for s in sorted(U) if os.path.exists(f"{sim.BARS}/{s}_5m.npz")]
cache = "/home/claude/bd/breadth.json"
if os.path.exists(cache): br = {int(k): v for k, v in json.load(open(cache)).items()}
else:
    tot = {}; above = {}
    for s in syms:
        D = swing.daily(s); c = D["c"]; day = D["day"]; q = D["qv"]
        m20 = pd.Series(c).rolling(20).mean().values
        for i in range(20, len(c)):
            if q[i] < 1e6 or not R.eligible(U, s, int(day[i]) * 1440): continue
            d = int(day[i]) + 1; tot[d] = tot.get(d, 0) + 1; above[d] = above.get(d, 0) + (c[i] > m20[i])
    br = {d: above[d] / tot[d] for d in tot if tot[d] >= 20}; json.dump(br, open(cache, "w"))
for y in (2023, 2024, 2025, 2026):
    v = [b for d, b in br.items() if dt.datetime.fromtimestamp(d * 86400, dt.timezone.utc).year == y]; print(y, "breadth ON days %.0f%%" % (np.mean(np.array(v) >= 0.5) * 100), flush=True)
EX = {"S": dict(stop_pct=0.06, tp_pct=0.12, max_hold_min=2880), "T": dict(stop_pct=0.06, arm_pct=0.06, trail_pct=0.08, max_hold_min=7200)}
years = [int(a) for a in sys.argv[1:]] or [2023]
for y in years:
    lo, hi = R.ymin(y), R.ymin(y + 1); res = {}
    for s in syms:
        H = R.to_hourly(sim.Sym.get(s)); hr = H["hour"]; pos = {h: k for k, h in enumerate(hr)}
        for k in range(len(hr)):
            if hr[k] % 24 != 6: continue
            t = int(hr[k] + 1) * 60
            if not (lo <= t < hi): continue
            j = pos.get(hr[k] - 24)
            if j is None: continue
            r24 = H["c"][k] / H["c"][j] - 1; hi24 = H["h"][j + 1:k + 1].max()
            if not (0.10 <= r24 <= 0.40) or H["c"][k] < hi24 * 0.90: continue
            if H["qv"][j + 1:k + 1].sum() < 1e6 or not R.eligible(U, s, t): continue
            on = br.get(t // 1440, 0) >= 0.5
            for ex, g in EX.items():
                tr = sim.simulate_exit(s, t, **g)
                if not tr: continue
                r_, _ = sim.net(tr, s); g_ = tr["exit"] / tr["entry"] - 1
                res.setdefault(f"OFF|{ex}", []).append((r_, g_))
                if on: res.setdefault(f"ON|{ex}", []).append((r_, g_))
    for k, v in sorted(res.items()):
        a = np.array(v); M = sim.metrics(a[:, 0]); print(y, k, "n", M["n"], "gross %.2f" % (a[:, 1].mean() * 100), "net", M["mean_pct"], "pf", M["pf"], "win", M["win_pct"], "ci", M["ci95_mean_pct"], flush=True)
