"""TA study (user-directed, 2026-12-17): every coin, every hour of a year. Features = classic indicators at the hour close.
Label = from the next 5m open, does price reach +5 % before -3 % within 24 h (stop first on ties)? Also counts +5 % opportunities.
Usage: python3 ta_study.py YEAR   -> writes DATA_ROOT/ta/YEAR.npz (features, labels, meta)"""
import os, sys, numpy as np, pandas as pd, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
OUT = f"{sim.ROOT}/ta"; os.makedirs(OUT, exist_ok=True)
FEAT = ["rsi14", "rsi14_4h", "dist_ema20", "dist_ema50", "ema20_gt_ema50", "macd_hist", "bb_pctb", "bb_width", "atr_pct", "vol_ratio",
        "r1", "r4", "r24", "r72", "dist_hi24", "dist_lo24", "taker_share", "btc_r24", "btc_above_ema20", "hour_utc", "dow"]

def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); u = pd.Series(np.where(d > 0, d, 0)).ewm(alpha=1 / n, adjust=False).mean(); v = pd.Series(np.where(d < 0, -d, 0)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + u / (v + 1e-12))).values

def hourly(S):
    b = S.b5; k = S.t5 // 60; u, idx = np.unique(k, return_index=True); last = np.r_[idx[1:] - 1, len(k) - 1]
    return dict(hour=u, o=b["o"][idx], h=np.maximum.reduceat(b["h"], idx), l=np.minimum.reduceat(b["l"], idx), c=b["c"][last],
                qv=np.add.reduceat(b["qv"], idx), tbq=np.add.reduceat(b["tbq"], idx), last5=last)

def features(H, btc):
    c, h, l, q = H["c"], H["h"], H["l"], H["qv"]; s = pd.Series(c)
    e20 = s.ewm(span=20, adjust=False).mean().values; e50 = s.ewm(span=50, adjust=False).mean().values
    m = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean(); mh = (m - m.ewm(span=9, adjust=False).mean()).values / c
    ma = s.rolling(20).mean().values; sd = s.rolling(20).std().values
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]]))); atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
    r4h = rsi(c[::4]) ; rsi4 = np.repeat(r4h, 4)[: len(c)]
    sh = lambda a, n: np.r_[np.full(n, np.nan), a[:-n]]
    hi24 = pd.Series(h).rolling(24).max().values; lo24 = pd.Series(l).rolling(24).min().values
    vr = q / (pd.Series(q).shift(1).rolling(24).mean().values + 1e-9)
    hr = H["hour"]; bpos = np.searchsorted(btc["hour"], hr); bpos = np.clip(bpos, 0, len(btc["hour"]) - 1); okb = btc["hour"][bpos] == hr
    F = np.vstack([rsi(c), rsi4, c / e20 - 1, c / e50 - 1, (e20 > e50).astype(float), mh, (c - (ma - 2 * sd)) / (4 * sd + 1e-12), 4 * sd / ma, atr / c, vr,
                   c / sh(c, 1) - 1, c / sh(c, 4) - 1, c / sh(c, 24) - 1, c / sh(c, 72) - 1, c / hi24 - 1, c / lo24 - 1,
                   np.divide(H["tbq"], q, out=np.full(len(q), 0.5), where=q > 0),
                   np.where(okb, btc["r24"][bpos], np.nan), np.where(okb, btc["ab20"][bpos], np.nan), (hr % 24).astype(float), (((hr // 24) + 3) % 7).astype(float)]).T
    return F.astype(np.float32)

def labels(S, H, up=0.05, dn=0.03, horizon=288):
    """For each hour i: entry = open of the 5m bar after the hour's last 5m bar. Returns (hit, maxgain24) using 5m highs/lows."""
    b = S.b5; o, h, l = b["o"], b["h"], b["l"]; n5 = len(o); ent = H["last5"] + 1
    ok = ent < n5 - 1; e = np.where(ok, o[np.minimum(ent, n5 - 1)], np.nan)
    first_up = np.full(len(ent), 10**9); first_dn = np.full(len(ent), 10**9); mg = np.zeros(len(ent))
    t5 = S.t5
    for k in range(horizon):
        j = np.minimum(ent + k, n5 - 1); valid = ok & (ent + k < n5) & (t5[j] - t5[np.minimum(ent, n5 - 1)] < 1440)
        hu = valid & (h[j] >= e * (1 + up)) & (first_up == 10**9); first_up[hu] = k
        hd = valid & (l[j] <= e * (1 - dn)) & (first_dn == 10**9); first_dn[hd] = k
        mg = np.where(valid, np.maximum(mg, h[j] / e - 1), mg)
    hit = (first_up < first_dn) & (first_up < 10**9)      # tie (same bar) -> counts as stop (first_dn <= first_up)
    return hit, mg, ok

if __name__ == "__main__":
    y = int(sys.argv[1]); lo, hi = R.ymin(y), R.ymin(y + 1); U = sim.universe()
    B = hourly(sim.Sym.get("BTCUSDT")); bc = pd.Series(B["c"])
    btc = dict(hour=B["hour"], r24=(bc / bc.shift(24) - 1).values, ab20=(bc > bc.ewm(span=20, adjust=False).mean()).astype(float).values)
    Fs, Ys, Gs, meta = [], [], [], []
    for s in sorted(U):
        if not os.path.exists(f"{sim.BARS}/{s}_5m.npz"): continue
        S = sim.Sym.get(s); H = hourly(S)
        if len(H["c"]) < 200: continue
        tmin = (H["hour"] + 1) * 60
        q24 = pd.Series(H["qv"]).rolling(24).sum().values
        sel = (tmin >= lo) & (tmin < hi) & (q24 >= 5e5)
        if sel.sum() == 0: continue
        el = np.array([R.eligible(U, s, int(t)) for t in tmin[sel]]); idx = np.where(sel)[0][el]
        if len(idx) == 0: continue
        F = features(H, btc); hit, mg, ok = labels(S, H)
        idx = idx[ok[idx]]
        Fs.append(F[idx]); Ys.append(hit[idx]); Gs.append(mg[idx].astype(np.float32)); meta += [(s, int(H["hour"][i])) for i in idx]
    F = np.vstack(Fs); Y = np.concatenate(Ys); G = np.concatenate(Gs)
    np.savez_compressed(f"{OUT}/{y}.npz", F=F, Y=Y, G=G, sym=np.array([m[0] for m in meta]), hour=np.array([m[1] for m in meta]), feat=np.array(FEAT))
    days = pd.DataFrame(dict(sym=[m[0] for m in meta], day=np.array([m[1] for m in meta]) // 24, g=G))
    cd = days[days.g >= 0.05].groupby(["sym", "day"]).size()
    print(y, "samples", len(Y), "hit(+5 before -3 within 24h) %.1f%%" % (Y.mean() * 100), "| coin-days with a +5% move within 24h:", len(cd),
          "| per day avg %.0f coins" % (len(cd) / days.day.nunique()), "| coins", days.sym.nunique())
