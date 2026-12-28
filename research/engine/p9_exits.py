"""P9 'dip off the low' — unchanged frozen rule tested on the full historical universe with 1m execution.
Signal at 1h close: r72<=-7.67%, close<=30d high*(1-0.3858), +13.55%<close/30d low-1<=+22.52%, qv24>300k.
Entry: open of minute close+2 (manual delay) + slippage; TP +5% (high > TP), SL -4% (fill min(SL,open), double slip), 24h time exit.
Also random baseline: same coins, same exits, entries at random eligible hours (same count)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import sim
from multiprocessing import Pool
os.environ.setdefault("COST_MODEL", "v2"); sim.COST_MODEL = "v2"
U = sim.universe(); B = sim.BARS; rng = np.random.default_rng(7)

EXITS = {  # declared 2026-12-28 before any result: (tp, sl, max_minutes, breakeven_at, trail)
 "V0_tp5_sl4_24h": (0.05, 0.04, 1440, None, None), "V1_tp8_sl4_24h": (0.08, 0.04, 1440, None, None),
 "V2_tp10_sl5_48h": (0.10, 0.05, 2880, None, None), "V3_trail_be3_t5_48h": (None, 0.04, 2880, 0.03, 0.05),
 "V4_tp3_sl3_12h": (0.03, 0.03, 720, None, None), "V5_time6h_sl6": (None, 0.06, 360, None, None)}
def trade_v(o, h, l, c, i0, slp, tp, sl, mx, be, tr):
    e = o[i0] * (1 + slp); TP = e * (1 + tp) if tp else None; S = e * (1 - sl); hi = e; end = min(i0 + mx, len(o))
    for j in range(i0, end):
        if np.isnan(o[j]): continue
        if l[j] <= S: return min(S, o[j]) * (1 - 2 * slp) * (1 - sim.FEE) ** 2 / e - 1
        if TP and h[j] > TP: return TP * (1 - slp) * (1 - sim.FEE) ** 2 / e - 1
        hi = max(hi, h[j])
        if be and hi >= e * (1 + be): S = max(S, e, hi * (1 - tr))   # updated after bar: applies from next minute
    cl = c[end - 1] if not np.isnan(c[end - 1]) else e
    return cl * (1 - slp) * (1 - sim.FEE) ** 2 / e - 1
def trade(o, h, l, c, i0, slp):
    e = o[i0] * (1 + slp); tp = e * 1.05; sl = e * 0.96; end = min(i0 + 1440, len(o))
    for j in range(i0, end):
        if np.isnan(o[j]): continue
        if l[j] <= sl: return min(sl, o[j]) * (1 - 2 * slp) * (1 - sim.FEE) ** 2 / e - 1, j
        if h[j] > tp: return tp * (1 - slp) * (1 - sim.FEE) ** 2 / e - 1, j
    cl = c[end - 1] if not np.isnan(c[end - 1]) else e
    return cl * (1 - slp) * (1 - sim.FEE) ** 2 / e - 1, end - 1

def run(sym):
    f = f"{B}/{sym}_1m.npy"
    if sym not in U or not os.path.exists(f): return []
    a = np.load(f, mmap_mode="r"); m0 = json.load(open(f"{B}/{sym}_meta.json"))["start_minute"]
    z = np.load(f"{B}/{sym}_5m.npz"); t5 = z["t"] // 60000; qv5 = z["qv"]
    off = (-m0) % 60; n = (len(a) - off) // 60
    if n < 800: return []
    A = np.asarray(a[off:off + n * 60]).reshape(n, 60, 4)
    H = np.nanmax(A[:, :, 1], 1); L = np.nanmin(A[:, :, 2], 1)
    C = A[:, -1, 3].copy(); bad = np.isnan(C)
    for k in range(1, n):                      # forward-fill close
        if bad[k]: C[k] = C[k - 1]
    h0 = (m0 + off) // 60
    qh = np.zeros(n); idx = (t5 // 60 - h0).astype(int); ok = (idx >= 0) & (idx < n)
    np.add.at(qh, idx[ok], qv5[ok]); q24 = np.convolve(qh, np.ones(24))[:n]
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hi = np.full(n, np.nan); lo = np.full(n, np.nan)
    hi[719:] = sw(np.nan_to_num(H, nan=-1), 720).max(1); lo[719:] = sw(np.nan_to_num(L, nan=1e18), 720).min(1)
    r72 = np.full(n, np.nan); r72[72:] = C[72:] / C[:-72] - 1
    u = U[sym]; hrs = (h0 + np.arange(n)) * 60 + 60          # minute at hour close
    live = (hrs >= u["start"] + 30 * 1440) & (hrs < u["end"] - 1440) & ~bad
    for s0, s1 in u["excl"]: live &= ~((hrs >= s0) & (hrs < s1))
    with np.errstate(invalid="ignore"):
        sig = live & (q24 > 3e5) & (r72 <= -0.0767) & (C / hi - 1 <= -0.3858) & (C / lo - 1 > 0.1355) & (C / lo - 1 <= 0.2252)
    o, hh, ll, cc = (np.asarray(a[:, k]) for k in range(4)); out = []; cool = -1
    def go(k, kind):
        i0 = off + (k + 1) * 60 + 2
        if i0 >= len(o) - 10 or np.isnan(o[i0]): return None
        r, j = trade(o, hh, ll, cc, i0, sim.slip(q24[k]))
        d = dict(sym=sym, kind=kind, t=int(hrs[k]), exit=int(m0 + j), ret=float(r), qv=float(q24[k]))
        if kind == "sig": d["v"] = {n: float(trade_v(o, hh, ll, cc, i0, sim.slip(q24[k]), *p)) for n, p in EXITS.items()}
        return d
    for k in np.flatnonzero(sig):
        if k <= cool: continue
        cool = k + 24; x = go(k, "sig")
        if x: out.append(x)
    ns = len([x for x in out]); cand = np.flatnonzero(live & (q24 > 3e5))
    if ns and len(cand):
        for k in np.random.default_rng(abs(hash(sym)) % 2**32).choice(cand, ns * 3):
            x = go(k, "rand")
            if x: out.append(x)
    return out

if __name__ == "__main__":
    syms = sorted({f[:-7] for f in os.listdir(B) if f.endswith("_1m.npy")})
    with Pool(2) as p: R = [x for r in p.imap_unordered(run, syms, 8) for x in r]
    json.dump(R, open("/home/claude/bd/p9_exits.json", "w")); print(len(R))
