import os, sys, json, numpy as np, pandas as pd, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
def signals(S, typ, K, lo, hi):
    H = R.to_hourly(S); o, h, l, c, q, t = H["o"], H["h"], H["l"], H["c"], H["qv"], H["t"]; n = len(c); out = []; last = -10**12
    if n < 200: return out
    lmin = pd.Series(l).rolling(7, center=True).min().values; hmax = pd.Series(h).rolling(7, center=True).max().values
    pl = np.where(l == lmin)[0]; ph = np.where(h == hmax)[0]; q24 = pd.Series(q).rolling(24).sum().values
    for i in range(100, n):
        if not (lo <= t[i] < hi) or q24[i] < 5e5 or t[i] - last < 1440: continue
        a = np.searchsorted(pl, i - 720); b = np.searchsorted(pl, i - 4, side="right"); lows = l[pl[a:b]]
        if len(lows) < K: continue
        cand = [x for x in lows if x < c[i] and (np.abs(lows / x - 1) <= 0.01).sum() >= K]
        if not cand: continue
        Sv = max(cand)
        a2 = np.searchsorted(ph, i - 720); b2 = np.searchsorted(ph, i - 4, side="right"); highs = h[ph[a2:b2]]; above = highs[highs > c[i] * 1.005]
        if len(above) == 0: continue
        Rv = above.min()
        ok = (l[i] <= Sv * 1.005 and c[i] > Sv and c[i] > o[i]) if typ == "TOUCH" else (l[i] < Sv * 0.99 and c[i] > Sv)
        if not ok: continue
        sp = 1 - Sv * 0.985 / c[i]; tp = Rv * 0.995 / c[i] - 1
        if not (0.015 <= sp <= 0.15) or tp < 2 * sp: continue
        out.append((int(t[i]), sp, tp)); last = t[i]
    return out
if __name__ == "__main__":
    y = int(sys.argv[1]); cfgs = [(ty, K) for ty in ("TOUCH", "SPRING") for K in (2, 3)]
    if len(sys.argv) > 2: cfgs = [tuple(x.split(":")) for x in sys.argv[2].split(",")]; cfgs = [(a, int(b)) for a, b in cfgs]
    U = sim.universe(); lo, hi = R.ymin(y), R.ymin(y + 1); res = {}
    for s in sorted(U):
        if not os.path.exists(f"{sim.BARS}/{s}_5m.npz"): continue
        S = sim.Sym.get(s)
        for ty, K in cfgs:
            for tm, sp, tp in signals(S, ty, K, lo, hi):
                if not R.eligible(U, s, tm): continue
                tr = sim.simulate_exit(s, tm, stop_pct=sp, tp_pct=tp, max_hold_min=4320)
                if tr: r_, sl = sim.net(tr, s); res.setdefault(f"{ty}:{K}", []).append(dict(sym=s, r=r_, gross=tr["exit"] / tr["entry"] - 1, entry_min=tr["entry_min"], exit_min=tr["exit_min"], entry=tr["entry"], stop_pct=sp, slip=sl, tp=tp))
    summ = {}
    for k, T in res.items():
        M = sim.metrics([x["r"] for x in T]); M["gross_pct"] = round(np.mean([x["gross"] for x in T]) * 100, 3); M["avg_stop_pct"] = round(np.mean([x["stop_pct"] for x in T]) * 100, 2); M["avg_target_pct"] = round(np.mean([x["tp"] for x in T]) * 100, 2)
        a7 = sim.account([dict(x) for x in T], 7.0, U); a7.pop("curve"); M["acct7"] = a7; summ[k] = M
        print(y, k, "n", M["n"], "gross", M["gross_pct"], "net", M["mean_pct"], "pf", M["pf"], "win", M["win_pct"], "stop~", M["avg_stop_pct"], "target~", M["avg_target_pct"], "ci", M["ci95_mean_pct"], "acct7", a7["end"], flush=True)
    os.makedirs("research/experiments/EXP-022_support_resistance/results", exist_ok=True)
    json.dump(summ, open(f"research/experiments/EXP-022_support_resistance/results/{y}.json", "w"), indent=1, default=str)
