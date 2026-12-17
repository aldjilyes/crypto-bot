"""Run a pre-registered experiment over a year: signals -> 1m exits -> net returns -> metrics + account + per-month/coin/regime.
Usage: python3 research/engine/run_exp.py EXP-001 2023"""
import json, os, sys, time, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim
EXITS = {"E11": dict(stop_pct=0.03, tp_pct=0.05, max_hold_min=1440), "E10": dict(stop_pct=0.06, tp_pct=0.04, max_hold_min=60), "E7": dict(stop_pct=0.025, tp_pct=0.05, max_hold_min=360), "E8": dict(stop_pct=0.03, arm_pct=0.03, trail_pct=0.02, max_hold_min=360), "E9": dict(stop_pct=0.05, tp_pct=0.10, max_hold_min=1440), "E5": dict(stop_pct=0.08, max_hold_min=1440), "E6": dict(stop_pct=0.08, arm_pct=0.05, trail_pct=0.03, max_hold_min=1440), "E3": dict(stop_pct=0.06, tp_pct=0.15, max_hold_min=4320), "E4": dict(stop_pct=0.06, arm_pct=0.06, trail_pct=0.08, max_hold_min=4320), "E1": dict(stop_pct=0.04, tp_pct=0.06, max_hold_min=720), "E2": dict(stop_pct=0.04, arm_pct=0.03, trail_pct=0.04, max_hold_min=1440)}
def ymin(y): return int(dt.datetime(y, 1, 1, tzinfo=dt.timezone.utc).timestamp() // 60)

def h1_signals(S, V, R, lo, hi):
    b = S.b5; qv = b["qv"]; n = len(qv); t = S.t5 + 5                      # signal time = bar close (minute)
    if n < 300: return []
    import pandas as pd
    med = pd.Series(qv).shift(1).rolling(288, min_periods=288).median().values
    cs = np.concatenate([[0], np.cumsum(qv)]); liq = np.full(n, 0.0); liq[288:] = cs[288:n] - cs[0:n - 288]
    ret = b["c"] / b["o"] - 1; tk = np.divide(b["tbq"], qv, out=np.zeros(n), where=qv > 0)
    m = (med > 0) & (qv >= V * med) & (ret >= R) & (ret <= 0.08) & (tk >= 0.55) & (liq >= 5e5) & (t >= lo) & (t < hi)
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


def agg(H, size):
    """Aggregate hourly dict into `size`-hour bars aligned to UTC (only complete groups)."""
    g = H["hour"] // size; u, idx, cnt = np.unique(g, return_index=True, return_counts=True)
    last = np.r_[idx[1:] - 1, len(g) - 1]; keep = cnt == size
    o = H["o"][idx]; c = H["c"][last]; h = np.maximum.reduceat(H["h"], idx); l = np.minimum.reduceat(H["l"], idx); q = np.add.reduceat(H["qv"], idx)
    return dict(t=((u + 1) * size * 60)[keep], o=o[keep], h=h[keep], l=l[keep], c=c[keep], qv=q[keep], hour=(u * size)[keep], idx=np.arange(keep.sum()))

def h3_signals(S, P, lo, hi):
    H = to_hourly(S); n = len(H["t"]); out = []; last = -10**12
    if n < 100: return out
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hi72 = np.full(n, np.nan); hi72[72:] = sw(H["h"][:-1], 72).max(1)[: n - 72]
    mq = np.full(n, np.nan); mq[24:] = sw(H["qv"][:-1], 24).mean(1)[: n - 24]
    contig = np.zeros(n, bool); contig[72:] = (H["hour"][72:] - H["hour"][:-72]) == 72
    brk = contig & (H["c"] > hi72) & (H["qv"] >= 2 * mq) & (mq * 24 >= 1e6)
    for b in np.where(brk)[0]:
        L = hi72[b]
        for i in range(b + 1, min(b + 25, n)):
            if H["l"][i] <= L * (1 + P) and L < H["c"][i] < L * 1.05:
                t = int(H["t"][i])
                if lo <= t < hi and t - last >= 4320: out.append((t, float(H["qv"][b] / mq[b]))); last = t
                break
    return out

def h4_signals(S, M, lo, hi):
    D = agg(to_hourly(S), 24); n = len(D["t"]); out = []; last = -10**12
    if n < 40: return out
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hi30 = np.full(n, np.nan); hi30[30:] = sw(D["h"][:-1], 30).max(1)[: n - 30]
    contig = np.zeros(n, bool); contig[30:] = (D["hour"][30:] - D["hour"][:-30]) == 720
    r7 = np.full(n, np.nan); r7[7:] = D["c"][7:] / D["c"][:-7] - 1; rd = D["c"] / D["o"] - 1
    m = contig & (D["c"] >= hi30) & (r7 >= M) & (D["qv"] >= 1e6) & (rd <= 0.25) & (D["t"] >= lo) & (D["t"] < hi)
    for i in np.where(m)[0]:
        if D["t"][i] - last >= 10080: out.append((int(D["t"][i]), float(r7[i]))); last = D["t"][i]
    return out

def h5_signals(S, Q, lo, hi):
    F = agg(to_hourly(S), 4); n = len(F["t"]); out = []; last = -10**12
    if n < 170: return out
    import pandas as pd
    r = (F["h"] - F["l"]) / F["c"]; mr = pd.Series(r).shift(1).rolling(20).mean().values
    qq = pd.Series(mr).rolling(120).quantile(Q).values
    hh = pd.Series(F["h"]).shift(1).rolling(20).max().values
    q6 = pd.Series(F["qv"]).rolling(6).sum().values
    contig = np.zeros(n, bool); contig[140:] = (F["hour"][140:] - F["hour"][:-140]) == 560
    m = contig & (mr <= qq) & (F["c"] > hh) & (r >= 2 * mr) & (F["c"] > F["o"]) & (q6 >= 1e6) & (F["t"] >= lo) & (F["t"] < hi)
    for i in np.where(m)[0]:
        if F["t"][i] - last >= 4320: out.append((int(F["t"][i]), float(r[i] / mr[i]))); last = F["t"][i]
    return out

_BTC = None
def btc_up(minute):
    """BTC last closed daily close > mean of the 30 closes before it (known at `minute`)."""
    global _BTC
    if _BTC is None:
        D = agg(to_hourly(sim.Sym("BTCUSDT")), 24); _BTC = (D["t"], D["c"])
    t, c = _BTC; j = np.searchsorted(t, minute, side="right") - 1
    return j >= 30 and c[j] > c[j - 30:j].mean()

_CRASH = None
def crash_counts(syms, U):
    """hour -> number of eligible coins with r72 <= -30 % at that hour close."""
    global _CRASH
    if _CRASH is None:
        from collections import Counter
        cnt = Counter()
        for s in syms:
            H = to_hourly(sim.Sym(s)); c = H["c"]; hr = H["hour"]
            pos = {h: k for k, h in enumerate(hr)}
            for k in range(len(hr)):
                j = pos.get(hr[k] - 72)
                if j is not None and c[k] / c[j] - 1 <= -0.30 and eligible(U, s, int(H["t"][k])): cnt[int(H["t"][k])] += 1
        _CRASH = cnt
    return _CRASH

def h7c_signals(S, lo, hi, counts):
    H = to_hourly(S); n = len(H["t"]); out = []; last = -10**12
    if n < 100: return out
    pos = {h: k for k, h in enumerate(H["hour"])}
    import pandas as pd
    l72 = pd.Series(H["l"]).rolling(72).min().values; q24 = pd.Series(H["qv"]).rolling(24).sum().values
    for k in range(72, n):
        t = int(H["t"][k])
        if not (lo <= t < hi) or counts.get(t, 0) < 10: continue
        j = pos.get(H["hour"][k] - 72)
        if j is None: continue
        if H["c"][k] / H["c"][j] - 1 <= -0.30 and H["c"][k] / l72[k] - 1 >= 0.08 and H["c"][k] > H["o"][k] and q24[k] >= 5e5 and t - last >= 1440:
            out.append((t, float(q24[k]))); last = t
    return out

def to_15m(S):
    b = S.b5; k = S.t5 // 15; u, idx = np.unique(k, return_index=True)
    return dict(t=(u + 1) * 15, o=b["o"][idx], h=np.maximum.reduceat(b["h"], idx), l=np.minimum.reduceat(b["l"], idx),
                c=b["c"][np.r_[idx[1:] - 1, len(k) - 1]], qv=np.add.reduceat(b["qv"], idx), tbq=np.add.reduceat(b["tbq"], idx))

def h6_signals(S, K, lo, hi):
    import pandas as pd
    F = to_15m(S); n = len(F["t"]); out = []; last = -10**12
    if n < 200: return out
    hh = pd.Series(F["h"]).shift(1).rolling(16).max().values; mq = pd.Series(F["qv"]).shift(1).rolling(96).mean().values
    rng = F["h"] - F["l"]; body = F["c"] - F["o"]; tk = np.divide(F["tbq"], F["qv"], out=np.zeros(n), where=F["qv"] > 0)
    m = (F["c"] > hh) & (body > 0) & (body >= 0.6 * rng) & (F["qv"] >= K * mq) & (tk >= 0.6) & (mq * 96 >= 5e6) & (F["c"] / F["o"] - 1 <= 0.06) & (F["t"] >= lo) & (F["t"] < hi)
    for i in np.where(m)[0]:
        if F["t"][i] - last >= 240: out.append((int(F["t"][i]), float(F["qv"][i] / mq[i]))); last = F["t"][i]
    return out

def h7_signals(S, K, lo, hi):
    import pandas as pd
    b = S.b5; k = S.t5 // 60; u, idx = np.unique(k, return_index=True)
    c = b["c"][np.r_[idx[1:] - 1, len(k) - 1]]; nn = np.add.reduceat(b["n"].astype(float), idx); qv = np.add.reduceat(b["qv"], idx); tbq = np.add.reduceat(b["tbq"], idx)
    t = (u + 1) * 60; n = len(t); out = []; last = -10**12
    if n < 100: return out
    mn = pd.Series(nn).shift(1).rolling(72).mean().values; q24 = pd.Series(qv).rolling(24).sum().values
    r1 = np.r_[np.nan, c[1:] / c[:-1] - 1]; tk = np.divide(tbq, qv, out=np.zeros(n), where=qv > 0)
    m = (nn >= K * mn) & (np.abs(r1) <= 0.02) & (tk >= 0.55) & (q24 >= 2e6) & (t >= lo) & (t < hi)
    for i in np.where(m)[0]:
        if t[i] - last >= 1440: out.append((int(t[i]), float(nn[i] / mn[i]))); last = t[i]
    return out

def h13_signals(S, lo, hi):
    b = S.b5; c = b["c"]; q = b["qv"]; t = S.t5 + 5; n = len(c); out = []; last = -10**12
    if n < 400: return out
    cs = np.concatenate([[0], np.cumsum(q)]); liq = np.zeros(n); liq[288:] = cs[288:n] - cs[:n - 288]
    contig = np.zeros(n, bool); contig[3:] = (S.t5[3:] - S.t5[:-3]) == 15
    r15 = np.full(n, np.nan); r15[3:] = c[3:] / c[:-3] - 1
    for i in np.where(contig & (r15 <= -0.10) & (liq >= 1e6) & (t >= lo) & (t < hi))[0]:
        if t[i] - last >= 60: out.append((int(t[i]), float(liq[i]))); last = t[i]
    return out

def h16_signals(S, F, lo, hi):
    f = f"{sim.ROOT}/funding/{S.s}.csv"
    if not os.path.exists(f): return []
    out = []; last = -10**12
    for line in open(f):
        a = line.strip().split(",")
        if len(a) < 3: continue
        t = int(a[0]) // 60000; r = float(a[2])
        if r > F or not (lo <= t < hi) or t - last < 1440: continue
        if S.qv24(t) < 1e6: continue
        out.append((t, -r)); last = t
    return out

def h17_signals(S, B, lo, hi):
    H = to_hourly(S); c = H["c"]; o = H["o"]; hr = H["hour"]; q = H["qv"]; n = len(c); out = []; last = -10**12
    if n < 100: return out
    pos = {h: k for k, h in enumerate(hr)}; q24 = np.convolve(q, np.ones(24), "full")[:n]; p = 4
    while p < n:
        j = pos.get(hr[p] - 4)
        if j is not None and q24[p] >= 1e6 and c[p] / c[j] - 1 >= 0.15:
            base = c[j]
            for i in range(p + 1, n):
                if hr[i] - hr[p] > 72: break
                if c[i] <= base * (1 + B) and c[i] > o[i]:
                    t = int(H["t"][i])
                    if lo <= t < hi and t - last >= 4320: out.append((t, float(q24[i]))); last = t
                    break
            p = p + 72; continue
        p += 1
    return out

def h21_signals(S, lo, hi):
    import pandas as pd
    H = to_hourly(S); c = H["c"]; n = len(c); out = []; last = -10**12
    if n < 100: return out
    cs = pd.Series(c); e20 = cs.ewm(span=20, adjust=False).mean().values; e50 = cs.ewm(span=50, adjust=False).mean().values
    q24 = pd.Series(H["qv"]).rolling(24).sum().values; d20 = c / e20 - 1; d50 = c / e50 - 1
    m = (d20 >= 0.00194) & (d20 < 0.00632) & (d50 < -0.04379) & (q24 >= 5e5) & (H["t"] >= lo) & (H["t"] < hi)
    m[:60] = False
    for i in np.where(m)[0]:
        if H["t"][i] - last >= 720: out.append((int(H["t"][i]), float(-d50[i]))); last = H["t"][i]
    return out

GRIDS = {"EXP-001": [dict(V=V, R=R, E=E) for V in (5, 10, 20) for R in (0.005, 0.015) for E in ("E1", "E2")],
         "EXP-002": [dict(W=W, M=M, E=E) for W in (0.06, 0.10) for M in (2, 4) for E in ("E1", "E2")],
         "EXP-003": [dict(P=P, E=E) for P in (0.005, 0.015) for E in ("E3", "E4")],
         "EXP-004": [dict(M4=M, E=E) for M in (0.20, 0.40) for E in ("E3", "E4")],
         "EXP-005": [dict(Q=Q, E=E) for Q in (0.10, 0.25) for E in ("E3", "E4")],
         "EXP-006": [dict(F="H3", P=0.005, E="E3"), dict(F="H3", P=0.015, E="E3"), dict(F="H4", M4=0.40, E="E3")],
         "EXP-007": [dict(E="E5"), dict(E="E6")],
         "EXP-013": [dict(E="E10")],
         "EXP-015": [dict(P=0.005, E="E3")],
         "EXP-016-SEL": [dict(F=-0.003, E="E9")],
         "EXP-021": [dict(E="E11"), dict(E="E9")],
         "EXP-017": [dict(B=B, E=E) for B in (0.0, 0.05) for E in ("E9", "E1")],
         "EXP-016": [dict(F=F, E=E) for F in (-0.001, -0.003) for E in ("E9", "E1")],
         "EXP-011": [dict(K=K, E=E) for K in (3, 6) for E in ("E7", "E8")],
         "EXP-012": [dict(K7=K, E=E) for K in (3, 6) for E in ("E9", "E2")]}
SIG = {"EXP-001": lambda S, c, lo, hi: h1_signals(S, c["V"], c["R"], lo, hi), "EXP-002": lambda S, c, lo, hi: h2_signals(S, c["W"], c["M"], lo, hi),
       "EXP-003": lambda S, c, lo, hi: h3_signals(S, c["P"], lo, hi), "EXP-004": lambda S, c, lo, hi: h4_signals(S, c["M4"], lo, hi),
       "EXP-005": lambda S, c, lo, hi: h5_signals(S, c["Q"], lo, hi),
       "EXP-016-SEL": lambda S, c, lo, hi: h16_signals(S, c["F"], lo, hi),
       "EXP-021": lambda S, c, lo, hi: h21_signals(S, lo, hi),
       "EXP-017": lambda S, c, lo, hi: h17_signals(S, c["B"], lo, hi),
       "EXP-016": lambda S, c, lo, hi: h16_signals(S, c["F"], lo, hi),
       "EXP-015": lambda S, c, lo, hi: h3_signals(S, c["P"], lo, hi),
       "EXP-013": lambda S, c, lo, hi: h13_signals(S, lo, hi),
       "EXP-011": lambda S, c, lo, hi: h6_signals(S, c["K"], lo, hi),
       "EXP-012": lambda S, c, lo, hi: h7_signals(S, c["K7"], lo, hi),
       "EXP-006": lambda S, c, lo, hi: [x for x in (h3_signals(S, c["P"], lo, hi) if c["F"] == "H3" else h4_signals(S, c["M4"], lo, hi)) if btc_up(x[0])]}

def eligible(U, s, m):
    u = U[s]; return u["start"] <= m < u["end"] and not any(a <= m < b for a, b in u["excl"])

def run(exp, year, cfgs=None, cost_mult=1.0, delay=sim.DELAY_MIN):
    U = sim.universe(); lo, hi = ymin(year), ymin(year + 1)
    syms = [s for s in U if os.path.exists(f"{sim.BARS}/{s}_5m.npz")]
    cfgs = cfgs or GRIDS[exp]; res = {}
    sig_cache = {}
    if exp == "EXP-007":
        cnts = crash_counts(syms, U); SIG["EXP-007"] = lambda S, c, lo_, hi_: h7c_signals(S, lo_, hi_, cnts)
    for cfg in cfgs:
        key = tuple((k, v) for k, v in cfg.items() if k != "E"); T = []
        for s in syms:
            if (s, key) not in sig_cache:
                S = sim.Sym.get(s)
                sig_cache[(s, key)] = SIG[exp](S, cfg, lo, hi)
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
    a37 = sim.account([dict(t) for t in T], start=37.0, universe_info=U); a37.pop("curve"); M["account_37usdt"] = a37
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
    for cfg, M in out.items(): print(cfg, "n", M["n"], "mean%", M.get("mean_pct"), "pf", M.get("pf"), "win", M.get("win_pct"), "acct7", M.get("account_7usdt", {}).get("end"), "acct37", M.get("account_37usdt", {}).get("end"))
    os.system(f"gzip -f {d}/results/trades_{year}.csv")
    print("seconds", round(time.time() - t0))
