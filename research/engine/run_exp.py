"""Run a pre-registered experiment over a year: signals -> 1m exits -> net returns -> metrics + account + per-month/coin/regime.
Usage: python3 research/engine/run_exp.py EXP-001 2023"""
import json, os, sys, time, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim
EXITS = {"E1": dict(stop_pct=0.04, tp_pct=0.06, max_hold_min=720), "E2": dict(stop_pct=0.04, arm_pct=0.03, trail_pct=0.04, max_hold_min=1440)}
def ymin(y): return int(dt.datetime(y, 1, 1, tzinfo=dt.timezone.utc).timestamp() // 60)

def h1_signals(S, V, R, lo, hi):
    b = S.b5; qv = b["qv"]; n = len(qv); t = S.t5 + 5                      # signal time = bar close (minute)
    if n < 300: return []
    from numpy.lib.stride_tricks import sliding_window_view as sw
    med = np.full(n, np.nan); med[288:] = np.median(sw(qv[:-1], 288), axis=1)[: n - 288]
    cs = np.concatenate([[0], np.cumsum(qv)]); liq = np.full(n, 0.0); liq[288:] = cs[288:n] - cs[0:n - 288]
    ret = b["c"] / b["o"] - 1; tk = np.divide(b["tbq"], qv, out=np.zeros(n), where=qv > 0)
    m = (qv >= V * med) & (ret >= R) & (ret <= 0.08) & (tk >= 0.55) & (liq >= 5e5) & (t >= lo) & (t < hi)
    out = []; last = -10**12
    for i in np.where(m)[0]:
        if t[i] - last >= 360: out.append((int(t[i]), float(qv[i] / med[i]))); last = t[i]
    return out

def to_hourly(S):
    b = S.b5; k = S.t5 // 60; u, idx = np.unique(k, return_index=True)
    red = lambda a, f: f.reduceat(a, idx)
    return dict(t=(u + 1) * 60, o=b["o"][idx], h=np.maximum.reduceat(b["h"], idx), l=np.minimum.reduceat(b["l"], idx),
                c=b["c"][np.r_[idx[1:] - 1, len(k) - 1]], qv=np.add.reduceat(b["qv"], idx), hour=u)

def h2_signals(S, W, M, lo, hi):
    H = to_hourly(S); n = len(H["t"])
    if n < 50: return []
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hi24 = np.full(n, np.nan); lo24 = np.full(n, np.nan); mq = np.full(n, np.nan)
    hi24[24:] = sw(H["h"][:-1], 24).max(1)[: n - 24]; lo24[24:] = sw(H["l"][:-1], 24).min(1)[: n - 24]; mq[24:] = sw(H["qv"][:-1], 24).mean(1)[: n - 24]
    contig = np.zeros(n, bool); contig[24:] = (H["hour"][24:] - H["hour"][:-24]) == 24     # no missing hours in window
    rng = (hi24 - lo24) / np.r_[np.nan, H["c"][:-1]]; ret = H["c"] / H["o"] - 1
    m = contig & (rng <= W) & (H["c"] > hi24) & (H["qv"] >= M * mq) & (ret <= 0.08) & (mq * 24 >= 5e5) & (H["t"] >= lo) & (H["t"] < hi)
    out = []; last = -10**12
    for i in np.where(m)[0]:
        if H["t"][i] - last >= 1440: out.append((int(H["t"][i]), float(H["qv"][i] / mq[i]))); last = H["t"][i]
    return out

GRIDS = {"EXP-001": [dict(V=V, R=R, E=E) for V in (5, 10, 20) for R in (0.005, 0.015) for E in ("E1", "E2")],
         "EXP-002": [dict(W=W, M=M, E=E) for W in (0.06, 0.10) for M in (2, 4) for E in ("E1", "E2")]}

def eligible(U, s, m):
    u = U[s]; return u["start"] <= m < u["end"] and not any(a <= m < b for a, b in u["excl"])

def run(exp, year, cfgs=None, cost_mult=1.0, delay=sim.DELAY_MIN):
    U = sim.universe(); lo, hi = ymin(year), ymin(year + 1)
    syms = [s for s in U if os.path.exists(f"{sim.BARS}/{s}_5m.npz")]
    cfgs = cfgs or GRIDS[exp]; res = {}
    sig_cache = {}
    for cfg in cfgs:
        key = tuple((k, v) for k, v in cfg.items() if k != "E"); T = []
        for s in syms:
            if (s, key) not in sig_cache:
                S = sim.Sym.get(s)
                sig_cache[(s, key)] = h1_signals(S, cfg["V"], cfg["R"], lo, hi) if exp == "EXP-001" else h2_signals(S, cfg["W"], cfg["M"], lo, hi)
            for m, rank in sig_cache[(s, key)]:
                if not eligible(U, s, m): continue
                tr = sim.simulate_exit(s, m, delay=delay, **EXITS[cfg["E"]])
                if tr is None: continue
                r, sl = sim.net(tr, s, cost_mult)
                T.append(dict(sym=s, sig_min=m, rank=rank, r=r, slip=sl, stop_pct=EXITS[cfg["E"]]["stop_pct"], **tr))
        res[json.dumps(cfg)] = T
    return res, U

def summarize(T, U, btc=None):
    r = [t["r"] for t in T]; M = sim.metrics(r)
    acc = sim.account([dict(t) for t in T], universe_info=U); acc.pop("curve")
    by_m = {}; by_c = {}
    for t in T:
        mo = time.strftime("%Y-%m", time.gmtime(t["entry_min"] * 60)); by_m.setdefault(mo, []).append(t["r"]); by_c.setdefault(t["sym"], []).append(t["r"])
    M["account_7usdt"] = acc
    M["monthly_mean_pct"] = {k: [len(v), round(np.mean(v) * 100, 2)] for k, v in sorted(by_m.items())}
    tot = sum(r) if r else 0; topc = sorted(((sum(v), k) for k, v in by_c.items()), reverse=True)[:3]
    M["top_coins_share_of_net"] = [(k, round(v / tot, 2) if tot > 0 else None) for v, k in topc]
    return M

if __name__ == "__main__":
    exp, year = sys.argv[1], int(sys.argv[2]); t0 = time.time()
    res, U = run(exp, year)
    out = {cfg: summarize(T, U) for cfg, T in res.items()}
    d = f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/experiments"; d = [f"{d}/{x}" for x in os.listdir(d) if x.startswith(exp)][0]
    os.makedirs(f"{d}/results", exist_ok=True); json.dump(out, open(f"{d}/results/{year}.json", "w"), indent=1)
    import csv
    with open(f"{d}/results/trades_{year}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cfg", "sym", "sig_min", "entry_min", "entry", "exit_min", "exit", "reason", "net_r", "slip"])
        for cfg, T in res.items():
            for t in T: w.writerow([cfg, t["sym"], t["sig_min"], t["entry_min"], t["entry"], t["exit_min"], t["exit"], t["reason"], round(t["r"], 6), t["slip"]])
    for cfg, M in out.items(): print(cfg, "n", M["n"], "mean%", M.get("mean_pct"), "pf", M.get("pf"), "win", M.get("win_pct"), "acct", M.get("account_7usdt", {}).get("end"))
    print("seconds", round(time.time() - t0))
