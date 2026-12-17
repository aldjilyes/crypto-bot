import os, sys, json, numpy as np, pandas as pd, talib, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
def bars(S, tf):
    b = S.b5; k = S.t5 // tf; u, idx = np.unique(k, return_index=True); last = np.r_[idx[1:] - 1, len(k) - 1]
    return dict(t=u * tf, o=b["o"][idx].astype(float), h=np.maximum.reduceat(b["h"], idx).astype(float), l=np.minimum.reduceat(b["l"], idx).astype(float),
                c=b["c"][last].astype(float), v=(np.add.reduceat(b["qv"], idx) / np.maximum(b["c"][last], 1e-12)).astype(float))
def bb(x, n, k):
    m = pd.Series(x).rolling(n).mean().values; s = pd.Series(x).rolling(n).std(ddof=0).values; return m - k * s, m, m + k * s
def sim_bars(B, i, tf, stop, roi, exit_sig, trail=None, max_min=10080):
    """Entry at open of bar i+1. roi: list of (minutes_from_entry, pct) ascending minutes. Returns (entry, exit, exit_idx, reason)."""
    n = len(B["o"])
    if i + 1 >= n: return None
    e = B["o"][i + 1]; st = e * (1 - stop); peak = e; tr_on = False
    for j in range(i + 1, n):
        el = (B["t"][j] - B["t"][i + 1])
        if el > max_min: return e, B["o"][j], j, "time"
        o, h, l, c = B["o"][j], B["h"][j], B["l"][j], B["c"][j]
        if l <= st: return e, min(st, o), j, "stop" if not tr_on else "trail"
        r = [p for m, p in roi if el >= m]; tgt = r[-1] if r else None
        if tgt is not None and h > e * (1 + tgt): return e, max(e * (1 + tgt), o) if tgt > 0 else o, j, "roi"
        if trail and h > peak:
            peak = h
            if peak >= e * (1 + trail[1]): tr_on = True; st = max(st, peak * (1 - trail[0]))
        if exit_sig is not None and exit_sig[j] and j + 1 < n: return e, B["o"][j + 1], j + 1, "signal"
    return None
def run_strategy(name, S, lo, hi):
    out = []
    if name == "ClucMay72018":
        B = bars(S, 5); c = B["c"]; tp = (B["h"] + B["l"] + c) / 3; low, mid, _ = bb(tp, 20, 2); ema = talib.EMA(c, 50)
        vm = pd.Series(B["v"]).rolling(30).mean().shift(1).values
        ent = (c < ema) & (c < 0.985 * low) & (B["v"] < vm * 20); ex = c > mid; tf = 5; stop, roi, trail = 0.05, [(0, 0.01)], None
    elif name == "Strategy002":
        B = bars(S, 5); c = B["c"]; tp = (B["h"] + B["l"] + c) / 3; low, _, _ = bb(tp, 20, 2)
        rsi = talib.RSI(c); sk, _ = talib.STOCH(B["h"], B["l"], c); sar = talib.SAR(B["h"], B["l"]); hm = talib.CDLHAMMER(B["o"], B["h"], B["l"], c)
        x = 0.1 * (rsi - 50); fr = (np.exp(2 * x) - 1) / (np.exp(2 * x) + 1)
        ent = (rsi < 30) & (sk < 20) & (low > c) & (hm == 100); ex = (sar > c) & (fr > 0.3); tf = 5; stop, roi, trail = 0.10, [(0, 0.05), (20, 0.04), (30, 0.03), (60, 0.01)], None
    elif name == "hlhb":
        B = bars(S, 240); c = B["c"]; hl2 = (c + B["o"]) / 2; rsi = talib.RSI(hl2, 10); e5 = talib.EMA(c, 5); e10 = talib.EMA(c, 10); adx = talib.ADX(B["h"], B["l"], c)
        up = lambda a, b: (a > b) & (np.r_[np.nan, a[:-1]] <= np.r_[np.nan, b[:-1]])
        ent = up(rsi, np.full_like(rsi, 50)) & up(e5, e10) & (adx > 25); ex = up(np.full_like(rsi, 50), rsi) & up(e10, e5) & (adx > 25)
        tf = 240; stop, roi, trail = 0.3211, [(0, 0.6225), (703, 0.2187), (2849, 0.0363), (5520, 0.0)], (0.0117, 0.0186)
    else: raise ValueError
    ent = np.nan_to_num(ent).astype(bool); ex = np.nan_to_num(ex).astype(bool); i = 0; n = len(B["t"])
    while i < n - 1:
        tclose = B["t"][i] + tf
        if ent[i] and lo <= tclose < hi:
            r = sim_bars(B, i, tf, stop, roi, ex, trail)
            if r:
                e, x, j, why = r; out.append((tclose, e, x, why, B["t"][min(j, n - 1)])); i = j; continue
        i += 1
    return out
def run_binhv45(S, lo, hi):
    m0 = S.m0; A = np.asarray(S.m1, dtype=float); a = int(max(0, lo - m0 - 100)); b = int(min(len(A), hi - m0)); X = A[a:b]
    if len(X) < 100: return []
    o, h, l, c = X.T; ok = ~np.isnan(c); low, mid, _ = bb(np.where(ok, c, np.nan), 40, 2)
    bbd = np.abs(mid - low); cd = np.abs(c - np.r_[np.nan, c[:-1]]); tail = np.abs(c - l); lowp = np.r_[np.nan, low[:-1]]
    ent = (lowp > 0) & (bbd > c * 0.007) & (cd > c * 0.017) & (tail < bbd * 0.025) & (c < lowp) & (c <= np.r_[np.nan, c[:-1]])
    out = []; last = -1
    for k in np.where(np.nan_to_num(ent).astype(bool))[0]:
        t = m0 + a + k + 1
        if t <= last or not (lo <= t < hi): continue
        tr = sim.simulate_exit(S.s, t, stop_pct=0.05, tp_pct=0.0125, max_hold_min=10080, delay=0)
        if tr: out.append((t, tr["entry"], tr["exit"], tr["reason"], tr["exit_min"])); last = tr["exit_min"]
    return out
if __name__ == "__main__":
    y = int(sys.argv[1]); names = sys.argv[2].split(","); U = sim.universe(); lo, hi = R.ymin(y), R.ymin(y + 1); res = {k: [] for k in names}
    for s in sorted(U):
        if not os.path.exists(f"{sim.BARS}/{s}_5m.npz"): continue
        S = sim.Sym.get(s)
        for nm in names:
            T = run_binhv45(S, lo, hi) if nm == "BinHV45" else run_strategy(nm, S, lo, hi)
            for tclose, e, x, why, tx in T:
                if not R.eligible(U, s, int(tclose)) or S.qv24(int(tclose)) < float(os.environ.get("MINQV", "1e6")): continue
                sl = sim.slip(S.qv24(int(tclose))); xs = sl * (2 if why in ("stop", "trail") else 1)
                res[nm].append(dict(sym=s, r=x * (1 - xs) * (1 - sim.FEE) / (e * (1 + sl) * (1 + sim.FEE)) - 1, g=x / e - 1, why=why))
    summ = {}
    for nm, T in res.items():
        M = sim.metrics([z["r"] for z in T]); M["gross_pct"] = round(np.mean([z["g"] for z in T]) * 100, 3) if T else None
        M["exit_mix"] = {k: sum(1 for z in T if z["why"] == k) for k in ("roi", "target", "stop", "trail", "signal", "time")}
        summ[nm] = M; print(y, nm, "n", M["n"], "gross", M.get("gross_pct"), "net", M.get("mean_pct"), "win", M.get("win_pct"), "pf", M.get("pf"), "exits", M["exit_mix"], flush=True)
    os.makedirs("research/experiments/EXP-023_open_source_freqtrade/results", exist_ok=True)
    json.dump(summ, open(f"research/experiments/EXP-023_open_source_freqtrade/results/{y}_{'_'.join(names)}.json", "w"), indent=1, default=str)
