"""Team C common library: support/resistance level engine on the UTC hourly panel + frozen-engine simulation.

Data: /home/claude/teamc_cache/panel_{o,h,l,c,qv}.npy (hourly UTC grid, copied from the Team B data-prep panel built
from SYM_5m.npz; row k covers [H0+60k, H0+60(k+1)) minutes and closes at H0+60(k+1)).
No look-ahead: a pivot on a TF-hour series at TF-bar g with half-width w is usable only from hourly row (g+w+1)*TF,
i.e. after TF-bar g+w has closed. Signals are evaluated at the close of an hourly row using rows <= that row.
Fills/costs: sim.simulate_exit (2-min delay, 1m bars, stop-first) and sim.net. Accounts: sim.account / account_multi.
"""
import sys, os, json, time, numpy as np
sys.path.insert(0, "/home/claude/crypto-bot/research/engine"); import sim, run_exp
C = "/home/claude/teamc_cache"; EXPD = "/home/claude/crypto-bot/research/experiments"
META = json.load(open(f"{C}/panel_meta.json")); SYMS = META["syms"]; H0 = META["H0"]; NH = META["NH"]
U = sim.universe()
SC = 1; BARM = 60; PANEL = C; TRANS = False
def close_min(r): return H0 + (np.asarray(r) + 1) * BARM
def ymin(y): return run_exp.ymin(y)
def year_rows(y):
    """rows whose close minute lies in [Jan 1 y, Jan 1 y+1) (2026: through the end of data = 2026-12-01)."""
    return (ymin(y) - H0) // BARM - 1, min(NH, (ymin(y + 1) - H0) // BARM - 1)

_P = {}
def P(f):
    if f not in _P: _P[f] = np.load(f"{PANEL}/panel_{f}.npy", mmap_mode="r")
    return _P[f]
def coin(j):
    d = {f: np.asarray(P(f)[j] if TRANS else P(f)[:, j], np.float64) for f in ("o", "h", "l", "c", "qv")}
    return d

# ---------- rolling helpers ----------
def rsum(x, w):
    x = np.nan_to_num(x); cs = np.concatenate([[0.0], np.cumsum(x)]); out = np.full(len(x), np.nan); out[w - 1:] = cs[w:] - cs[:-w]; return out
def rmax(x, w):   # trailing window max over rows [i-w+1, i] (identical to a sliding-window max; O(n) filter)
    out = np.full(len(x), np.nan); y = np.where(np.isnan(x), -np.inf, x); out[w - 1:] = _trail(y, w, np.maximum)[w - 1:]; return out
def rmin(x, w):
    out = np.full(len(x), np.nan); y = np.where(np.isnan(x), np.inf, x); out[w - 1:] = _trail(y, w, np.minimum)[w - 1:]; return out
def _trail(y, w, op):
    """trailing window reduce over [i-w+1, i] via doubling (O(n log w)); rows i < w-1 are not valid (caller drops them)."""
    pad = np.inf if op is np.minimum else -np.inf; powers = []; p = y.copy(); s_ = 1
    while s_ <= w: powers.append((s_, p)); q = p.copy(); q[s_:] = op(p[s_:], p[:-s_]); p = q; s_ *= 2
    res = None; covered = 0
    for s_, p in reversed(powers):            # p[i] = op over [i-s_+1, i]; shift by `covered` and combine
        if covered + s_ <= w:
            sh = np.full_like(p, pad); sh[covered:] = p[:len(p) - covered]
            res = sh if res is None else op(res, sh); covered += s_
    return res
def ffill(x):
    idx = np.where(~np.isnan(x), np.arange(len(x)), 0); np.maximum.accumulate(idx, out=idx); return x[idx]

# ---------- sparse table: first index >= start (and < limit) where arr <= thr ----------
class MinST:
    def __init__(self, a):
        self.a = a; self.t = [a]; k = 1
        while 2 * k <= len(a):
            p = self.t[-1]; self.t.append(np.minimum(p[:-k], p[k:])); k *= 2
    def first_le(self, start, thr, limit):
        start = np.asarray(start, np.int64); pos = start.copy(); limit = np.minimum(np.asarray(limit, np.int64), len(self.a))
        for j in range(len(self.t) - 1, -1, -1):
            step = 1 << j; T = self.t[j]; ok = pos + step <= limit
            v = T[np.clip(pos, 0, len(T) - 1)]; jump = ok & (v > thr); pos = np.where(jump, pos + step, pos)
        return np.where(pos < limit, pos, -1)
    def range_min(self, a, b):   # min over [a, b), b > a
        a = np.asarray(a, np.int64); b = np.asarray(b, np.int64); n = np.maximum(b - a, 1); k = np.floor(np.log2(n)).astype(int)
        out = np.empty(len(a))
        for kk in np.unique(k):
            m = k == kk; T = self.t[kk]; out[m] = np.minimum(T[a[m]], T[b[m] - (1 << kk)])
        return out

# ---------- pivots ----------
def tf_bars(d, tf):
    if tf == 1: return d["h"], d["l"]
    n = NH // tf
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore")
        h = np.nanmax(d["h"][:n * tf].reshape(n, tf), 1); l = np.nanmin(d["l"][:n * tf].reshape(n, tf), 1)
    return h, l
def pivots(x, w, low=True):
    """indices g where x[g] is the min (max) of x[g-w..g+w] (no NaN in window); plateaus keep the first."""
    from numpy.lib.stride_tricks import sliding_window_view as sw
    if len(x) < 2 * w + 1: return np.array([], int)
    W = sw(x, 2 * w + 1); ext = W.min(1) if low else W.max(1); ok = ~np.isnan(W).any(1)
    g = np.where(ok & (x[w:len(x) - w] == ext))[0] + w
    if len(g): g = g[np.r_[True, ~((np.diff(g) == 1) & (x[g[1:]] == x[g[:-1]]))]]
    return g

def level_set(d, tf, w, low=True):
    """dict(val, g, m0 (first hourly row after the pivot bar), a (first usable hourly row))"""
    h, l = tf_bars(d, tf); x = l if low else h; g = pivots(x, w, low)
    return dict(val=x[g], g=g, m0=(g + 1) * tf, a=(g + w + 1) * tf, tf=tf)

def count_near(vals_g, ref_val, ref_g, other_val, other_g, lb_bars, tol):
    """for each ref level, number of `other` levels with g in [ref_g - lb_bars, ref_g) and |other/ref - 1| <= tol"""
    if len(other_g) == 0: return np.zeros(len(ref_g), int)
    lo = np.searchsorted(other_g, ref_g - lb_bars, "left"); hi = np.searchsorted(other_g, ref_g, "left"); cnt = np.zeros(len(ref_g), int)
    W = int((hi - lo).max()) if len(hi) else 0
    for k in range(W):
        idx = lo + k; m = idx < hi; ii = np.clip(idx, 0, len(other_g) - 1)
        cnt += m & (np.abs(other_val[ii] / ref_val - 1) <= tol)
    return cnt

# ---------- context (per coin) ----------
_BTC = None
def btc():
    global _BTC
    if _BTC is None:
        c = ffill(coin(SYMS.index("BTCUSDT"))["c"]); a, b, e = 720 * SC, 72 * SC, 24 * SC
        sma = rsum(c, a) / a; r72 = np.full(NH, np.nan); r72[b:] = c[b:] / c[:-b] - 1
        r24 = np.full(NH, np.nan); r24[e:] = c[e:] / c[:-e] - 1
        _BTC = dict(up30=c > sma, r72=r72, r24=r24)
    return _BTC

def context(d):
    c = ffill(d["c"]); n = NH; X = {}
    k = SC; X["qv24"] = rsum(d["qv"], 24 * k); X["qvm168"] = rsum(d["qv"], 168 * k) / (168 * k)
    X["hi24"] = rmax(d["h"], 24 * k); X["hi168"] = rmax(d["h"], 168 * k); X["lo168"] = rmin(d["l"], 168 * k)
    r24 = np.full(n, np.nan); r24[24 * k:] = c[24 * k:] / c[:-24 * k] - 1; X["r24"] = r24
    r6 = np.full(n, np.nan); r6[6 * k:] = c[6 * k:] / c[:-6 * k] - 1; X["r6"] = r6
    X["sma480"] = rsum(c, 480 * k) / (480 * k); X["sma1200"] = rsum(c, 1200 * k) / (1200 * k); X["sma200"] = rsum(c, 200 * k) / (200 * k)
    tr = np.maximum(d["h"], np.r_[np.nan, c[:-1]]) - np.minimum(d["l"], np.r_[np.nan, c[:-1]])
    X["atr24"] = rsum(tr, 24 * k) / (24 * k)
    return X

# ---------- support-test events ----------
def support_tests(d, lv, B, tol, LB, pl_all=None, ph_all=None, tolK=0.01):
    """First test of each fresh support level. Level = pivot low L. Bounce: a high >= L(1+B) after the pivot with no low < L
    before it. Test: first hourly row t after the bounce with low <= L(1+tol); kept only if t >= a (level confirmed) and
    t - m0 <= LB hours. Returns arrays (L, t, K = earlier pivot lows within tolK in LB, RR = earlier pivot highs within tolK)."""
    if len(lv["g"]) == 0: return None
    lo = np.where(np.isnan(d["l"]), np.inf, d["l"]); nh = np.where(np.isnan(d["h"]), np.inf, -d["h"])
    STl = d.get("_STl") or MinST(lo); d["_STl"] = STl
    STh = d.get("_STh") or MinST(nh); d["_STh"] = STh
    L = lv["val"]; m0 = lv["m0"]; a = lv["a"]; lim = np.minimum(m0 + LB, NH)
    ok = m0 < NH - 2
    mb = STh.first_le(np.minimum(m0, NH - 1), -L * (1 + B), lim); ok &= mb >= 0
    mbs = np.where(ok, mb, m0)
    rm = STl.range_min(np.minimum(m0, NH - 1), np.minimum(mbs + 1, NH)); ok &= rm >= L
    t = STl.first_le(np.minimum(mbs + 1, NH - 1), L * (1 + tol), lim); ok &= (t >= 0) & (t >= a)
    idx = np.where(ok)[0]
    if len(idx) == 0: return None
    tfh = lv["tf"]; lbb = LB // tfh
    K = count_near(None, L[idx], lv["g"][idx], L, lv["g"], lbb, tolK)
    RR = count_near(None, L[idx], lv["g"][idx], ph_all["val"], ph_all["g"], lbb, tolK) if ph_all is not None else np.zeros(len(idx), int)
    return dict(L=L[idx], t=t[idx], g=lv["g"][idx], m0=m0[idx], K=K, RR=RR, age=t[idx] - m0[idx])

def windows(d, t, N):
    """arrays [n, N+1] of o,h,l,c,qv at rows t..t+N (NaN beyond the end)."""
    I = t[:, None] + np.arange(N + 1)[None, :]; m = I < NH; I = np.minimum(I, NH - 1)
    return {f: np.where(m, d[f][I], np.nan) for f in ("o", "h", "l", "c", "qv")}

def entry_rows(E, Wd, kind, N, sd=0.01, maxsweep=0.06, rc=0.0):
    """Returns (row offset r>=0 from t, or -1; low used for stop) per event.
    touch  : at t: c > L and c > o and l >= L(1-sd)           (test held, green close)
    spring : at t: l < L(1-sd), l >= L(1-maxsweep), c > L(1+rc)   (same-bar false breakdown)
    reclaim: first r in [0,N]: min low so far < L(1-sd), >= L(1-maxsweep), and c[r] > L(1+rc)  (false breakdown, reclaim within N h)
    confirm: first r in [1,N]: c[r] > max high of rows t..r-1, no low below l[t] after t, c[r] > L  (test then break of test-bar high)"""
    L = E["L"][:, None]; o, h, l, c = Wd["o"], Wd["h"], Wd["l"], Wd["c"]; n = len(E["L"])
    lowcum = np.fmin.accumulate(np.where(np.isnan(l), np.inf, l), 1)
    r = np.full(n, -1); stoplow = np.full(n, np.nan)
    if kind == "touch":
        ok = (c[:, 0] > L[:, 0]) & (c[:, 0] > o[:, 0]) & (l[:, 0] >= L[:, 0] * (1 - sd)); r[ok] = 0
    elif kind == "spring":
        ok = (l[:, 0] < L[:, 0] * (1 - sd)) & (l[:, 0] >= L[:, 0] * (1 - maxsweep)) & (c[:, 0] > L[:, 0] * (1 + rc)); r[ok] = 0
    elif kind == "reclaim":
        cond = (lowcum < L * (1 - sd)) & (lowcum >= L * (1 - maxsweep)) & (c > L * (1 + rc))
        cond[:, N + 1:] = False; has = cond.any(1); r[has] = cond.argmax(1)[has]
        # invalidate if swept deeper than maxsweep before reclaim
    elif kind == "confirm":
        hmax = np.fmax.accumulate(np.where(np.isnan(h), -np.inf, h), 1); prevh = np.c_[np.full(n, np.inf), hmax[:, :-1]]
        lafter = np.fmin.accumulate(np.where(np.isnan(l[:, 1:]), np.inf, l[:, 1:]), 1); lafter = np.c_[np.full(n, np.inf), lafter]
        cond = (c > prevh) & (lafter >= l[:, [0]]) & (c > L); cond[:, 0] = False
        has = cond.any(1); r[has] = cond.argmax(1)[has]
    ii = np.where(r >= 0)[0]; stoplow[ii] = lowcum[ii, r[ii]]
    return r, stoplow

def resistance_above(phl, row, price, LB, buf=0.005, return_idx=False):
    """lowest confirmed pivot high (a <= row, m0 >= row - LB) above price*(1+buf); NaN if none."""
    out = np.full(len(row), np.nan); oi = np.full(len(row), -1)
    if phl is None or len(phl["g"]) == 0: return (out, oi) if return_idx else out
    order = np.argsort(phl["a"], kind="stable"); A = phl["a"][order]; V = phl["val"][order]; M0 = phl["m0"][order]
    for i, (rw, p) in enumerate(zip(row, price)):
        k = np.searchsorted(A, rw, "right")
        if k == 0: continue
        v = V[:k]; m = (M0[:k] >= rw - LB) & (v > p * (1 + buf))
        if m.any(): q = np.where(m)[0][np.argmin(v[m])]; out[i] = v[q]; oi[i] = order[q]
    return (out, oi) if return_idx else out

# ---------- simulation / reporting ----------
def simulate(sigs, exit_fn=None):
    """sigs: list of dicts with sym, row, stop_pct, tp_pct(optional), arm_pct, trail_pct, hold_h. Uses the frozen engine."""
    T = []
    for s in sorted(sigs, key=lambda x: (x["sym"], x["row"])):
        m = int(close_min(s["row"]))
        if not run_exp.eligible(U, s["sym"], m): continue
        tr = sim.simulate_exit(s["sym"], m, stop_pct=s["stop_pct"], tp_pct=s.get("tp_pct"), arm_pct=s.get("arm_pct"),
                               trail_pct=s.get("trail_pct"), max_hold_min=int(s.get("hold_h", 72) * 60))
        if tr is None: continue
        r, sl = sim.net(tr, s["sym"]); gr = tr["exit"] / tr["entry"] - 1
        if s.get("tp2_pct") is not None:      # second half-position with another target (partial exit); average of the two legs
            tr2 = sim.simulate_exit(s["sym"], m, stop_pct=s["stop_pct"], tp_pct=s["tp2_pct"], max_hold_min=int(s.get("hold_h", 72) * 60))
            r2, _ = sim.net(tr2, s["sym"]); r = (r + r2) / 2; gr = (gr + tr2["exit"] / tr2["entry"] - 1) / 2
            tr = dict(tr, exit_min=max(tr["exit_min"], tr2["exit_min"]), reason=tr["reason"] + "+" + tr2["reason"])
        T.append(dict(sym=s["sym"], sig_min=m, rank=s.get("rank", 0.0), r=r, gross=gr, slip=sl,
                      stop_pct=s["stop_pct"], tp=s.get("tp_pct") or np.nan, **tr))
    T.sort(key=lambda t: t["entry_min"]); return T

def summarize(T):
    if not T: return dict(n=0)
    M = sim.metrics([t["r"] for t in T]); g = np.array([t["gross"] for t in T])
    M["gross_pct"] = round(g.mean() * 100, 3); M["avg_stop_pct"] = round(np.mean([t["stop_pct"] for t in T]) * 100, 2)
    tp = np.array([t["tp"] for t in T], float); M["avg_target_pct"] = round(np.nanmean(tp) * 100, 2) if (~np.isnan(tp)).any() else None
    for st in (7.0, 37.0):
        a = sim.account([dict(t) for t in T], start=st, universe_info=U); a.pop("curve"); M[f"acct_{int(st)}"] = a
    M["acct_37_5slots"] = sim.account_multi([dict(t) for t in T], start=37.0, slots=5, universe_info=U)
    by_m, by_c, by_r = {}, {}, {}
    for t in T:
        mo = time.strftime("%Y-%m", time.gmtime(t["entry_min"] * 60)); by_m.setdefault(mo, []).append(t["r"]); by_c.setdefault(t["sym"], []).append(t["r"])
        by_r.setdefault(t["reason"], []).append(t["r"])
    M["monthly"] = {k: [len(v), round(np.mean(v) * 100, 2)] for k, v in sorted(by_m.items())}
    M["exit_reasons"] = {k: [len(v), round(np.mean(v) * 100, 2)] for k, v in by_r.items()}
    tot = sum(t["r"] for t in T); cs = sorted(((sum(v), k) for k, v in by_c.items()), reverse=True)
    M["sum_net_pct"] = round(tot * 100, 1); M["top_coins"] = [(k, round(v * 100, 1)) for v, k in cs[:3]]
    M["top_coin_share"] = round(cs[0][0] / tot, 3) if tot > 0 else None; M["n_coins"] = len(by_c)
    return M

def line(name, M):
    if M.get("n", 0) == 0: return f"{name}: n=0"
    return (f"{name}: n={M['n']} gross={M['gross_pct']}% net={M['mean_pct']}% win={M['win_pct']}% pf={M['pf']} "
            f"stop~{M['avg_stop_pct']}% tgt~{M['avg_target_pct']}% exTop5={M['mean_ex_top5_pct']}% topcoin={M['top_coin_share']} "
            f"acct7={M['acct_7']['end']}({M['acct_7']['trades']}tr dd{M['acct_7']['max_dd']}%) acct37={M['acct_37']['end']}")

def save(folder, tag, res, trades=None):
    d = f"{EXPD}/{folder}/results"; os.makedirs(d, exist_ok=True)
    json.dump(res, open(f"{d}/{tag}.json", "w"), indent=1, default=str)
    if trades:
        import csv, gzip
        with gzip.open(f"{d}/trades_{tag}.csv.gz", "wt", newline="") as f:
            w = csv.writer(f); w.writerow(["cfg", "sym", "sig_min", "entry_min", "entry", "exit_min", "exit", "reason", "gross", "net", "stop_pct", "tp"])
            for k, T in trades.items():
                for t in T: w.writerow([k, t["sym"], t["sig_min"], t["entry_min"], t["entry"], t["exit_min"], t["exit"], t["reason"], round(t["gross"], 6), round(t["r"], 6), round(t["stop_pct"], 5), t["tp"]])

# ---------- generic support-scenario signal builder ----------
DEF = dict(tf=1, w=3, B=0.03, tol=0.005, LB=720, tolK=0.01, K_min=0, RR_min=0, kind="touch", N=6, sd=0.01, maxsweep=0.06, rc=0.0,
           buf=0.005, smin=0.015, smax=0.08, target="res", rtf=1, rw=3, rr_min=2.0, tp_R=None, arm_R=None, trail=None, hold_h=72,
           qv_min=5e5, vspike=None, wick=None, btc_up=None, trend=None, r24_max=None, d7_max=None, d7_min=None, cooldown=24, max_age=None,
           min_age=None, round_lvl=None, vmax=None, qv_max=None, trend2=None, btc72_max=None,
           bx=0.01, tolr=0.01, bstop=0.02, bo_r6_max=None, bo_r24_max=None, KR_min=None, width=None, rs=None, W=720, width_max=0.4, tfrac=0.5, conf=None, act_min=None, hours=None, atr_k=None, partial_R=None, VP=720, BW=0.01, HV=1.5)

def _key(cfg, fields):
    return json.dumps({k: cfg[k] for k in fields}, sort_keys=True)
LEVEL_FIELDS = ("tf", "w", "B", "tol", "LB", "tolK", "kind", "N", "sd", "maxsweep", "rc", "buf", "rtf", "rw")

def build_support(cfg, verbose=True):
    """All candidate signals 2023-01..2026-11 for the level/entry part of cfg, with features (cached)."""
    import pickle, hashlib
    key = "v3" + ("" if SC == 1 else f"SC{SC}") + _key(cfg, LEVEL_FIELDS); fn = f"{C}/sup_{hashlib.md5(key.encode()).hexdigest()[:12]}.pkl"
    if os.path.exists(fn): return pickle.load(open(fn, "rb"))
    r0 = year_rows(2023)[0]; out = []; t0 = time.time(); B = btc()
    for j, s in enumerate(SYMS):
        d = coin(j)
        if np.isnan(d["c"][r0:]).all(): continue
        lv = level_set(d, cfg["tf"], cfg["w"], True); ph = level_set(d, cfg["tf"], cfg["w"], False)
        E = support_tests(d, lv, cfg["B"], cfg["tol"], cfg["LB"], ph_all=ph, tolK=cfg["tolK"])
        if E is None: continue
        keep = E["t"] >= r0 - cfg["N"] - 1
        E = {k: v[keep] for k, v in E.items()}
        if len(E["t"]) == 0: continue
        Wd = windows(d, E["t"], cfg["N"]); r, slow = entry_rows(E, Wd, cfg["kind"], cfg["N"], cfg["sd"], cfg["maxsweep"], cfg["rc"])
        ii = np.where(r >= 0)[0]
        if len(ii) == 0: continue
        srow = E["t"][ii] + r[ii]; ok = (srow >= r0) & (srow < NH); ii, srow = ii[ok], srow[ok]
        if len(ii) == 0: continue
        X = context(d); c = d["c"][srow]
        phr = ph if (cfg["rtf"], cfg["rw"]) == (cfg["tf"], cfg["w"]) else level_set(d, cfg["rtf"], cfg["rw"], False)
        R, Ri = resistance_above(phr, srow, c, cfg["LB"], return_idx=True)
        KRall = count_near(None, phr["val"], phr["g"], phr["val"], phr["g"], cfg["LB"] // cfg["rtf"], cfg["tolK"]) if len(phr["g"]) else np.zeros(0, int)
        KR = np.where(Ri >= 0, KRall[np.clip(Ri, 0, max(len(KRall) - 1, 0))] if len(KRall) else -1, -1)
        dl = level_set(d, 24 * SC, 3, True); dh = level_set(d, 24 * SC, 3, False)
        def near(lv_, rows_, vals_):
            o_ = np.zeros(len(rows_), int)
            if len(lv_["g"]) == 0: return o_
            for q, (rw_, v_) in enumerate(zip(rows_, vals_)):
                m_ = (lv_["a"] <= rw_) & (lv_["m0"] >= rw_ - 4320 * SC) & (np.abs(lv_["val"] / v_ - 1) <= 0.01); o_[q] = m_.sum()
            return o_
        CDL = near(dl, E["t"][ii], E["L"][ii]); CDH = near(dh, E["t"][ii], E["L"][ii])
        t = E["t"][ii]; L = E["L"][ii]; stop = np.minimum(L, slow[ii]) * (1 - cfg["buf"])
        hh, ll, oo, cc = d["h"][t], d["l"][t], d["o"][t], d["c"][t]; rng = np.maximum(hh - ll, 1e-12)
        for k in range(len(ii)):
            sr = int(srow[k]); tk = int(t[k])
            out.append(dict(sym=s, row=sr, t=tk, L=float(L[k]), c=float(c[k]), stop_pct=float(1 - stop[k] / c[k]), R=float(R[k]),
                            K=int(E["K"][ii[k]]), RR=int(E["RR"][ii[k]]), age=int(E["age"][ii[k]]), KR=int(KR[k]), cdl=int(CDL[k]), cdh=int(CDH[k]),
                            act7=float(X["hi168"][sr] / X["lo168"][sr] - 1), r72=float(d["c"][sr] / d["c"][sr - 72 * SC] - 1) if sr >= 72 * SC else np.nan,
                            qv24=float(X["qv24"][sr]), vsp=float(d["qv"][tk] / X["qvm168"][tk - 1]) if tk > 0 and X["qvm168"][tk - 1] > 0 else np.nan,
                            wick=float((min(oo[k], cc[k]) - ll[k]) / rng[k]), r24=float(X["r24"][sr]), r6=float(X["r6"][sr]),
                            d7=float(c[k] / X["hi168"][sr] - 1), d24=float(c[k] / X["hi24"][sr] - 1),
                            tr480=float(c[k] / X["sma480"][sr] - 1), tr1200=float(c[k] / X["sma1200"][sr] - 1), tr200=float(c[k] / X["sma200"][sr] - 1),
                            atr=float(X["atr24"][sr] / c[k]), btc_up=bool(B["up30"][sr]), btc72=float(B["r72"][sr]), btc24=float(B["r24"][sr]), hour=int(((sr + 1) // SC) % 24)))
        if verbose and j % 100 == 0: print("  built", j, s, len(out), round(time.time() - t0), flush=True)
    pickle.dump(out, open(fn, "wb")); return out

def round_number(x, tol):
    e = np.floor(np.log10(x)); m = x / 10 ** e        # mantissa in [1,10)
    grid = np.array([1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10]); return np.abs(grid / m - 1).min() <= tol

def select(sigs, cfg):
    """Apply filters + exit params; per-coin cooldown (keeps the first signal). Returns signal dicts for simulate()."""
    out = []; last = {}
    for s in sorted(sigs, key=lambda x: (x["row"], x["sym"])):
        sp = s["stop_pct"] + (cfg["atr_k"] * s["atr"] if cfg["atr_k"] else 0.0)
        if not (cfg["smin"] <= sp <= cfg["smax"]): continue
        if s["qv24"] < cfg["qv_min"] or s["K"] < cfg["K_min"] or s["RR"] < cfg["RR_min"]: continue
        if cfg["vspike"] is not None and not (s["vsp"] >= cfg["vspike"]): continue
        if cfg["vmax"] is not None and not (s["vsp"] < cfg["vmax"]): continue
        if cfg["qv_max"] is not None and not (s["qv24"] < cfg["qv_max"]): continue
        if cfg["trend2"] is not None and not (s[cfg["trend2"][0]] > cfg["trend2"][1]): continue
        if cfg["btc72_max"] is not None and not (s["btc72"] <= cfg["btc72_max"]): continue
        if cfg["conf"] == "dlow" and not s.get("cdl", 0) >= 1: continue
        if cfg["conf"] == "dany" and not (s.get("cdl", 0) + s.get("cdh", 0)) >= 1: continue
        if cfg["act_min"] is not None and not (s.get("act7", 0) >= cfg["act_min"]): continue
        if cfg["hours"] is not None and not (cfg["hours"][0] <= s["hour"] < cfg["hours"][1]): continue
        if cfg["rs"] and not (s["btc24"] <= -0.015 and s["r24"] > s["btc24"]): continue
        if cfg["KR_min"] is not None and not (s.get("KR", -1) >= cfg["KR_min"]): continue
        if cfg["width"] is not None and not (cfg["width"][0] <= s["R"] / s["L"] - 1 <= cfg["width"][1]): continue
        if cfg["bo_r6_max"] is not None and not (s["bo_r6"] <= cfg["bo_r6_max"]): continue
        if cfg["bo_r24_max"] is not None and not (s["bo_r24"] <= cfg["bo_r24_max"]): continue
        if cfg["wick"] is not None and not (s["wick"] >= cfg["wick"]): continue
        if cfg["btc_up"] is not None and s["btc_up"] != cfg["btc_up"]: continue
        if cfg["trend"] is not None and not (s[cfg["trend"][0]] > cfg["trend"][1]): continue
        if cfg["r24_max"] is not None and not (s["r24"] <= cfg["r24_max"]): continue
        if cfg["d7_max"] is not None and not (s["d7"] <= cfg["d7_max"]): continue
        if cfg["d7_min"] is not None and not (s["d7"] >= cfg["d7_min"]): continue
        if cfg["max_age"] is not None and s["age"] > cfg["max_age"]: continue
        if cfg["min_age"] is not None and s["age"] < cfg["min_age"]: continue
        if cfg["round_lvl"] is not None and not round_number(s["L"], cfg["round_lvl"]): continue
        x = dict(sym=s["sym"], row=s["row"], stop_pct=sp, hold_h=cfg["hold_h"], rank=-sp)
        if cfg["target"] == "res":
            if np.isnan(s["R"]): continue
            tp = s["R"] * 0.995 / s["c"] - 1
            if tp < cfg["rr_min"] * sp: continue
            x["tp_pct"] = tp
            if cfg["partial_R"]: x["tp_pct"] = cfg["partial_R"] * sp; x["tp2_pct"] = tp
        elif cfg["target"] == "R":
            x["tp_pct"] = cfg["tp_R"] * sp
        if cfg["arm_R"] is not None: x["arm_pct"] = cfg["arm_R"] * sp; x["trail_pct"] = cfg["trail"]
        if s["row"] - last.get(s["sym"], -10**9) < cfg["cooldown"] * SC: continue
        last[s["sym"]] = s["row"]; out.append(x)
    return out

def run_configs(folder, cfgs, years, build=build_support):
    """cfgs: dict name -> partial cfg (merged with DEF). Prints and saves per-year metrics."""
    res = {}; trades = {}
    for name, part in cfgs.items():
        cfg = dict(DEF, **part); sigs = build(cfg)
        for y in years:
            a, b = year_rows(y); S = select([s for s in sigs if a <= s["row"] < b], cfg)
            T = simulate(S); M = summarize(T); res[f"{name}|{y}"] = M; trades[f"{name}|{y}"] = T
            print(y, line(name, M), flush=True)
    for y in years:
        save(folder, str(y), {k: v for k, v in res.items() if k.endswith(str(y))}, {k: v for k, v in trades.items() if k.endswith(str(y))})
    return res

def write_result(folder, verdict):
    import glob
    rows = []
    for f in sorted(glob.glob(f"{EXPD}/{folder}/results/20*.json")):
        for k, M in json.load(open(f)).items():
            name, y = k.split("|")
            if M.get("n", 0) == 0: rows.append(f"| {y} | {name} | 0 |" + " – |" * 10); continue
            rows.append(f"| {y} | {name} | {M['n']} | {M['gross_pct']} | {M['mean_pct']} | {M['win_pct']} | {M['pf']} | {M['avg_stop_pct']} | {M['avg_target_pct']} | "
                        f"{M['mean_ex_top5_pct']} | {M['top_coin_share']} | {M['acct_7']['end']} ({M['acct_7']['trades']} tr) | {M['acct_37']['end']} |")
    hdr = ("| year | config | n | gross % | net % | win % | PF | avg stop % | avg target % | mean ex-top5 % | top coin share of net | acct 7 end | acct 37 end |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    open(f"{EXPD}/{folder}/RESULT.md", "w").write(f"# {folder} — RESULT\n\n{verdict}\n\n" + hdr + "\n".join(rows) +
        "\n\nAccount columns: sim.account, one position, whole balance, start 7 / 37 USDT. An end of ~4.7–5 means the balance fell below the 5 USDT min notional and trading stopped.\n")
def log(row):
    open(f"{EXPD}/TEAMC-00_log.md", "a").write(row + "\n")

# ---------- resistance breakout events ----------
BO_FIELDS = ("tf", "w", "B", "bx", "LB", "tolK", "kind", "N", "tolr", "buf", "bstop", "rtf", "rw")
def build_breakout(cfg, verbose=True):
    """Resistance = pivot high H (tf, w) that was rejected: a low <= H(1-B) occurs before any high > H.
    Breakout = first hourly close > H(1+bx) after the rejection, after confirmation, within LB h of the pivot.
    kind 'bo'    : signal at the breakout close; stop = H(1-bstop).
    kind 'retest': first row r in (b, b+N] with low <= H(1+tolr) and close > H, no close < H(1-buf) in (b, r]; stop = min(H, retest low)(1-buf).
    kind 'retest_hold': as retest, but the signal is the first later close (within N of b) above the retest bar's high."""
    import pickle, hashlib
    key = "BO" + _key(cfg, BO_FIELDS); fn = f"{C}/bo_{hashlib.md5(key.encode()).hexdigest()[:12]}.pkl"
    if os.path.exists(fn): return pickle.load(open(fn, "rb"))
    r0 = year_rows(2023)[0]; out = []; t0 = time.time(); Bt = btc(); N = cfg["N"]
    for j, s in enumerate(SYMS):
        d = coin(j)
        if np.isnan(d["c"][r0:]).all(): continue
        ph = level_set(d, cfg["tf"], cfg["w"], False)
        if len(ph["g"]) == 0: continue
        lo = np.where(np.isnan(d["l"]), np.inf, d["l"]); nh = np.where(np.isnan(d["h"]), np.inf, -d["h"]); nc = np.where(np.isnan(d["c"]), np.inf, -d["c"])
        STl, STh, STc = MinST(lo), MinST(nh), MinST(nc)
        H = ph["val"]; m0 = ph["m0"]; a = ph["a"]; lim = np.minimum(m0 + cfg["LB"], NH); ok = m0 < NH - 2
        mb = STl.first_le(np.minimum(m0, NH - 1), H * (1 - cfg["B"]), lim); ok &= mb >= 0; mbs = np.where(ok, mb, m0)
        ok &= -STh.range_min(np.minimum(m0, NH - 1), np.minimum(mbs + 1, NH)) <= H
        b = STc.first_le(np.minimum(mbs + 1, NH - 1), -H * (1 + cfg["bx"]), lim); ok &= (b >= 0) & (b >= a)
        idx = np.where(ok)[0]; idx = idx[b[idx] >= r0 - N - 1]
        if len(idx) == 0: continue
        K = count_near(None, H[idx], ph["g"][idx], H, ph["g"], cfg["LB"] // cfg["tf"], cfg["tolK"])
        Hv = H[idx]; bb = b[idx]; Wd = windows(d, bb, N); n = len(idx)
        o_, h_, l_, c_ = Wd["o"], Wd["h"], Wd["l"], Wd["c"]
        if cfg["kind"] == "bo":
            r = np.zeros(n, int); slow = Hv * (1 - cfg["bstop"]) / (1 - cfg["buf"])
        else:
            closebad = np.fmin.accumulate(np.where(np.isnan(c_), np.inf, c_), 1) < Hv[:, None] * (1 - cfg["buf"])
            cond = (l_ <= Hv[:, None] * (1 + cfg["tolr"])) & (c_ > Hv[:, None]) & ~closebad; cond[:, 0] = False
            has = cond.any(1); rt = np.where(has, cond.argmax(1), -1); r = rt.copy()
            if cfg["kind"] == "retest_hold":
                r = np.full(n, -1)
                for i in np.where(has)[0]:
                    k = rt[i]; hi = h_[i, k]
                    for q in range(k + 1, N + 1):
                        if np.isnan(c_[i, q]) or c_[i, q] < Hv[i] * (1 - cfg["buf"]): break
                        if c_[i, q] > hi: r[i] = q; break
            lowcum = np.fmin.accumulate(np.where(np.isnan(l_), np.inf, l_), 1)
            slow = np.where(rt >= 0, lowcum[np.arange(n), np.clip(r, 0, N)], np.nan)
            slow = np.where(rt >= 0, np.minimum(Hv, np.where(np.isnan(slow), Hv, slow)), np.nan)
            # use the low from the retest bar onward
            rl = np.array([np.nanmin(l_[i, rt[i]:r[i] + 1]) if r[i] >= 0 else np.nan for i in range(n)])
            slow = np.minimum(Hv, rl)
        ii = np.where(r >= 0)[0]
        if len(ii) == 0: continue
        srow = bb[ii] + r[ii]; okr = (srow >= r0) & (srow < NH); ii, srow = ii[okr], srow[okr]
        if len(ii) == 0: continue
        X = context(d); c = d["c"][srow]
        phr = ph if (cfg["rtf"], cfg["rw"]) == (cfg["tf"], cfg["w"]) else level_set(d, cfg["rtf"], cfg["rw"], False)
        R = resistance_above(phr, srow, c, cfg["LB"])
        stop = slow[ii] * (1 - cfg["buf"])
        for k in range(len(ii)):
            sr = int(srow[k]); bk = int(bb[ii[k]])
            out.append(dict(sym=s, row=sr, t=bk, L=float(Hv[ii[k]]), c=float(c[k]), stop_pct=float(1 - stop[k] / c[k]), R=float(R[k]),
                            K=int(K[ii[k]]), RR=0, age=int(bk - m0[idx[ii[k]]]), qv24=float(X["qv24"][sr]),
                            vsp=float(d["qv"][bk] / X["qvm168"][bk - 1]) if X["qvm168"][bk - 1] > 0 else np.nan,
                            wick=float((d["c"][bk] - d["o"][bk]) / max(d["h"][bk] - d["l"][bk], 1e-12)),
                            r24=float(X["r24"][sr]), r6=float(X["r6"][sr]), bo_r6=float(X["r6"][bk]), bo_r24=float(X["r24"][bk]),
                            d7=float(c[k] / X["hi168"][sr] - 1), d24=float(c[k] / X["hi24"][sr] - 1),
                            tr480=float(c[k] / X["sma480"][sr] - 1), tr1200=float(c[k] / X["sma1200"][sr] - 1), tr200=float(c[k] / X["sma200"][sr] - 1),
                            atr=float(X["atr24"][sr] / c[k]), btc_up=bool(Bt["up30"][sr]), btc72=float(Bt["r72"][sr]), btc24=float(Bt["r24"][sr]), hour=int((sr + 1) % 24)))
        if verbose and j % 100 == 0: print("  built", j, s, len(out), round(time.time() - t0), flush=True)
    pickle.dump(out, open(fn, "wb")); return out

# ---------- range-low spring (Wyckoff) ----------
def build_range_spring(cfg, verbose=True):
    """Range = prior window [t-W, t-24) of hourly bars. L = lowest low in it, Hr = highest high in it.
    Sideways: Hr/L - 1 <= width_max and the low L was set >= 72 h before t.
    Spring: at hourly bar t, low < L(1-sd) (sweep, not below L(1-maxsweep)) and close > L (same-bar reclaim).
    Stop = sweep low × (1-buf). Target: L + frac × (Hr − L). Fields compatible with select()."""
    import pickle, hashlib
    key = "RS" + json.dumps({k: cfg[k] for k in ("W", "width_max", "sd", "maxsweep", "buf", "tfrac")}, sort_keys=True)
    fn = f"{C}/rs_{hashlib.md5(key.encode()).hexdigest()[:12]}.pkl"
    if os.path.exists(fn): return pickle.load(open(fn, "rb"))
    from numpy.lib.stride_tricks import sliding_window_view as sw
    r0 = year_rows(2023)[0]; out = []; Bt = btc(); W = cfg["W"]
    for j, s in enumerate(SYMS):
        d = coin(j)
        if np.isnan(d["c"][r0:]).all(): continue
        l = np.where(np.isnan(d["l"]), np.inf, d["l"]); h = np.where(np.isnan(d["h"]), -np.inf, d["h"]); n = NH
        span = W - 24
        Lw = np.full(n, np.nan); Hw = np.full(n, np.nan); Lage = np.full(n, -1)
        V = sw(l, span); Lw[W:] = V.min(1)[:n - W]; Lage[W:] = (span - 1 - V.argmin(1))[:n - W] + 24   # bars ago at row t
        Hw[W:] = sw(h, span).max(1)[:n - W]
        ok = np.isfinite(Lw) & np.isfinite(Hw) & (Hw / Lw - 1 <= cfg["width_max"]) & (Lage >= 72)
        ok &= (d["l"] < Lw * (1 - cfg["sd"])) & (d["l"] >= Lw * (1 - cfg["maxsweep"])) & (d["c"] > Lw)
        ok[:max(r0, W)] = False; rows = np.where(ok)[0]
        if len(rows) == 0: continue
        X = context(d)
        for sr in rows:
            c = d["c"][sr]; L = Lw[sr]; stop = d["l"][sr] * (1 - cfg["buf"]); tgt = L + cfg["tfrac"] * (Hw[sr] - L)
            out.append(dict(sym=s, row=int(sr), t=int(sr), L=float(L), c=float(c), stop_pct=float(1 - stop / c), R=float(tgt / 0.995),
                            K=0, RR=0, KR=0, age=int(Lage[sr]), qv24=float(X["qv24"][sr]),
                            vsp=float(d["qv"][sr] / X["qvm168"][sr - 1]) if X["qvm168"][sr - 1] > 0 else np.nan,
                            wick=float((min(d["o"][sr], c) - d["l"][sr]) / max(d["h"][sr] - d["l"][sr], 1e-12)), r24=float(X["r24"][sr]), r6=float(X["r6"][sr]),
                            d7=float(c / X["hi168"][sr] - 1), d24=float(c / X["hi24"][sr] - 1), tr480=float(c / X["sma480"][sr] - 1),
                            tr1200=float(c / X["sma1200"][sr] - 1), tr200=float(c / X["sma200"][sr] - 1), atr=float(X["atr24"][sr] / c),
                            btc_up=bool(Bt["up30"][sr]), btc72=float(Bt["r72"][sr]), btc24=float(Bt["r24"][sr]), hour=int((sr + 1) % 24)))
    pickle.dump(out, open(fn, "wb")); return out

def use_15m():
    """Switch the module to the 15-minute panel (rows = 15 min). tf, w, LB, N in level configs are then in 15m rows;
    hold_h stays in hours; context windows (24 h, 168 h, ...) and cooldown are converted to rows."""
    global SC, BARM, PANEL, TRANS, NH, _P, _BTC
    m = json.load(open(f"{C}/m15/panel_meta.json")); assert m["syms"] == SYMS and m["H0"] == H0
    SC = 4; BARM = 15; PANEL = f"{C}/m15"; TRANS = True; NH = m["NH"]; _P = {}; _BTC = None

# ---------- volume-profile (HVN) supports ----------
def build_vprofile(cfg, verbose=True):
    """Hourly mode only. At each UTC day start D, volume profile of the previous VP hours: hourly quote volume binned by typical price
    (h+l+c)/3 into log bins of width BW. Smoothed (3-bin mean). HVN = local max with volume >= HV × mean of non-empty bins.
    Support nodes = HVNs <= day-open/(1+B). During day D (24 rows) the first bar with low <= node×(1+tol) is a test of that node;
    touch: green close above node and low >= node×(1-sd); reclaim: low < node×(1-sd) (>= node×(1-maxsweep)) and close > node (same bar).
    Target = next HVN above close×1.005; stop = min(node, test low)×(1-buf)."""
    import pickle, hashlib
    key = "VP" + json.dumps({k: cfg[k] for k in ("VP", "BW", "HV", "B", "tol", "kind", "sd", "maxsweep", "buf")}, sort_keys=True)
    fn = f"{C}/vp_{hashlib.md5(key.encode()).hexdigest()[:12]}.pkl"
    if os.path.exists(fn): return pickle.load(open(fn, "rb"))
    assert SC == 1
    r0 = year_rows(2023)[0]; out = []; Bt = btc(); VP, BW = cfg["VP"], cfg["BW"]
    for j, s in enumerate(SYMS):
        d = coin(j)
        if np.isnan(d["c"][r0:]).all(): continue
        tp = (d["h"] + d["l"] + d["c"]) / 3; lt = np.log(tp); X = None
        for D in range(max(VP, (r0 // 24) * 24), NH - 24, 24):
            w = slice(D - VP, D); x = lt[w]; v = d["qv"][w]; m = ~np.isnan(x) & ~np.isnan(v)
            if m.sum() < VP * 0.8 or np.isnan(d["o"][D]): continue
            b = np.floor(x[m] / BW).astype(np.int64); b0 = b.min(); hist = np.bincount(b - b0, weights=v[m])
            if len(hist) < 5: continue
            hs = np.convolve(hist, np.ones(3) / 3, "same"); mean = hs[hs > 0].mean()
            pk = np.where((hs[1:-1] >= hs[:-2]) & (hs[1:-1] > hs[2:]) & (hs[1:-1] >= cfg["HV"] * mean))[0] + 1
            if len(pk) == 0: continue
            nodes = np.exp((pk + b0 + 0.5) * BW); op = d["o"][D]
            sup = nodes[nodes <= op / (1 + cfg["B"])]
            if len(sup) == 0: continue
            L = sup.max()   # nearest node below
            seg_l = d["l"][D:D + 24]; hit = np.where(seg_l <= L * (1 + cfg["tol"]))[0]
            if len(hit) == 0: continue
            t = D + hit[0]; o, h, l, c = d["o"][t], d["h"][t], d["l"][t], d["c"][t]
            if cfg["kind"] == "touch": ok = c > L and c > o and l >= L * (1 - cfg["sd"])
            else: ok = l < L * (1 - cfg["sd"]) and l >= L * (1 - cfg["maxsweep"]) and c > L
            if not ok or t < r0: continue
            above = nodes[nodes > c * 1.005]; R = above.min() if len(above) else np.nan
            if X is None: X = context(d)
            stop = min(L, l) * (1 - cfg["buf"])
            out.append(dict(sym=s, row=int(t), t=int(t), L=float(L), c=float(c), stop_pct=float(1 - stop / c), R=float(R), K=0, RR=0, KR=0, age=0,
                            qv24=float(X["qv24"][t]), vsp=float(d["qv"][t] / X["qvm168"][t - 1]) if X["qvm168"][t - 1] > 0 else np.nan,
                            wick=float((min(o, c) - l) / max(h - l, 1e-12)), r24=float(X["r24"][t]), r6=float(X["r6"][t]),
                            d7=float(c / X["hi168"][t] - 1), d24=float(c / X["hi24"][t] - 1), tr480=float(c / X["sma480"][t] - 1),
                            tr1200=float(c / X["sma1200"][t] - 1), tr200=float(c / X["sma200"][t] - 1), atr=float(X["atr24"][t] / c),
                            btc_up=bool(Bt["up30"][t]), btc72=float(Bt["r72"][t]), btc24=float(Bt["r24"][t]), hour=int((t + 1) % 24)))
        if verbose and j % 100 == 0: print("  built", j, s, len(out), flush=True)
    pickle.dump(out, open(fn, "wb")); return out
