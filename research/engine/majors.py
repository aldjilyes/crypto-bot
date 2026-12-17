import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, swing
FEE = sim.FEE; SL = 0.0003
def run(D, rule):
    d, o, h, l, c = D["day"], D["o"], D["h"], D["l"], D["c"]; n = len(d); pos = False; trades = []; eq = np.ones(n)
    for i in range(50, n - 1):
        ma = c[i - 49:i + 1].mean()
        sig_in = c[i] > ma if rule == "MA50" else c[i] > h[i - 20:i].max()
        sig_out = c[i] < ma if rule == "MA50" else c[i] < l[i - 10:i].min()
        if not pos and sig_in: pos = True; e = o[i + 1]; ed = d[i + 1]
        elif pos and sig_out:
            x = o[i + 1]; trades.append(dict(day=int(ed), exit_day=int(d[i + 1]), r=x * (1 - SL) * (1 - FEE) / (e * (1 + SL) * (1 + FEE)) - 1)); pos = False
    return trades
def daily_curve(D, trades, y):
    # equity at year level: compound trades whose entry is in year y (trades spanning years counted in entry year)
    rs = [t["r"] for t in trades if swing.yr(t["day"]) == y]; eq = np.cumprod([1 + r for r in rs]) if rs else np.array([1.0])
    pk = np.maximum.accumulate(eq); return dict(n=len(rs), mean_pct=round(np.mean(rs) * 100, 2) if rs else None, win_pct=round(np.mean(np.array(rs) > 0) * 100) if rs else None,
        compounded_pct=round((eq[-1] - 1) * 100, 1), worst_trade_pct=round(min(rs) * 100, 1) if rs else None, max_dd_trades_pct=round((1 - (eq / pk).min()) * 100, 1))
out = {}
for s in ("BTCUSDT", "ETHUSDT"):
    D = swing.daily(s)
    bh = {y: round((D["c"][[swing.yr(x) == y for x in D["day"]]][-1] / D["o"][[swing.yr(x) == y for x in D["day"]]][0] - 1) * 100, 1) for y in (2023, 2024, 2025)}
    for rule in ("MA50", "DC20/10"):
        T = run(D, rule); out[f"{s}_{rule}"] = {"buy_hold_pct": bh, **{y: daily_curve(D, T, y) for y in (2023, 2024, 2025)}}
        print(s, rule, "B&H", bh, {y: out[f"{s}_{rule}"][y] for y in (2023, 2024, 2025)})
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments/EXP-010_majors_trend/results.json"), "w"), indent=1)
