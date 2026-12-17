"""Team B common library: panel access, eligibility, trade simulation via the frozen engine, reporting."""
import sys, os, json, time, gzip, csv, numpy as np
sys.path.insert(0, "/home/claude/crypto-bot/research/engine"); import sim, run_exp
C = "/home/claude/teamb_cache"; EXPD = "/home/claude/crypto-bot/research/experiments"
META = json.load(open(f"{C}/panel_meta.json")); SYMS = META["syms"]; H0 = META["H0"]; NH = META["NH"]
U = sim.universe()
def ymin(y): return run_exp.ymin(y)
def close_min(k): return H0 + (np.asarray(k) + 1) * 60       # minute at which hour row k closes
def row_of_close(m): return (m - H0) // 60 - 1

_P = {}
def P(f):
    if f not in _P: _P[f] = np.load(f"{C}/panel_{f}.npy", mmap_mode="r")
    return _P[f]

_E = None
def elig():
    """bool [NH, nsym]: pair eligible at the close of row k (engine rule) and has a close."""
    global _E
    if _E is None:
        cm = close_min(np.arange(NH)); E = np.zeros((NH, len(SYMS)), bool)
        for j, s in enumerate(SYMS):
            u = U[s]; e = (cm >= u["start"]) & (cm < u["end"])
            for a, b in u["excl"]: e &= ~((cm >= a) & (cm < b))
            E[:, j] = e
        _E = E & ~np.isnan(np.asarray(P("c")))
    return _E

def rolling_sum(X, w):
    X = np.nan_to_num(np.asarray(X, np.float64)); cs = np.cumsum(X, 0); out = cs.copy(); out[w:] = cs[w:] - cs[:-w]; out[:w - 1] = np.nan
    return out
_Q = None
def qv24():
    global _Q
    if _Q is None: _Q = rolling_sum(P("qv"), 24).astype(np.float32)
    return _Q
def age_days():
    st = np.array([U[s]["start"] for s in SYMS]); return (close_min(np.arange(NH))[:, None] - st[None, :]) / 1440.0
def ret(h):
    c = np.asarray(P("c"), np.float64); r = np.full_like(c, np.nan); r[h:] = c[h:] / c[:-h] - 1; return r
def market_median(r, liq_min=1e6):
    m = elig() & (qv24() >= liq_min) & ~np.isnan(r); X = np.where(m, r, np.nan)
    with np.errstate(all="ignore"): return np.nanmedian(X, 1)
def year_rows(y): return row_of_close(ymin(y)), row_of_close(ymin(y + 1))   # rows whose close is in [y, y+1)

def simulate(signals, exit_kw):
    """signals: list of (sig_min, sym, rank). Returns trades with gross/net."""
    T = []
    for m, s, rank in sorted(signals, key=lambda x: (x[1], x[0])):
        tr = sim.simulate_exit(s, int(m), **exit_kw)
        if tr is None: continue
        r, sl = sim.net(tr, s)
        T.append(dict(sym=s, sig_min=int(m), rank=float(rank), r=r, gross=tr["exit"] / tr["entry"] - 1, slip=sl, stop_pct=exit_kw["stop_pct"], **tr))
    T.sort(key=lambda t: t["entry_min"]); return T

def summarize(T):
    if not T: return dict(n=0)
    M = sim.metrics([t["r"] for t in T]); g = np.array([t["gross"] for t in T])
    M["gross_mean_pct"] = round(g.mean() * 100, 3); M["gross_win_pct"] = round((g > 0).mean() * 100, 1)
    for st in (7.0, 37.0):
        a = sim.account([dict(t) for t in T], start=st, universe_info=U); a.pop("curve"); M[f"acct_{int(st)}"] = a
    a = sim.account_multi([dict(t) for t in T], start=37.0, slots=5, universe_info=U); M["acct_37_5slots"] = a
    by_m = {}; by_c = {}; by_r = {}
    for t in T:
        mo = time.strftime("%Y-%m", time.gmtime(t["entry_min"] * 60)); by_m.setdefault(mo, []).append(t["r"]); by_c.setdefault(t["sym"], []).append(t["r"])
        by_r.setdefault(t["reason"], []).append(t["r"])
    M["monthly"] = {k: [len(v), round(np.mean(v) * 100, 2)] for k, v in sorted(by_m.items())}
    M["exit_reasons"] = {k: [len(v), round(np.mean(v) * 100, 2)] for k, v in by_r.items()}
    tot = sum(t["r"] for t in T); topc = sorted(((sum(v), k) for k, v in by_c.items()), reverse=True)[:3]
    M["top_coins"] = [(k, round(v * 100, 1)) for v, k in topc]; M["n_coins"] = len(by_c); M["sum_net_pct"] = round(tot * 100, 1)
    return M

def line(name, M):
    if M.get("n", 0) == 0: return f"{name}: n=0"
    return (f"{name}: n={M['n']} gross={M['gross_mean_pct']}% net={M['mean_pct']}% win={M['win_pct']}% pf={M['pf']} "
            f"ci={[float(x) for x in M['ci95_mean_pct']]} acct7={M['acct_7']['end']}({M['acct_7']['trades']}tr,dd{M['acct_7']['max_dd']}%) "
            f"acct37={M['acct_37']['end']} acct37x5={M['acct_37_5slots']['end']}")

def save(exp, year, res):
    d = [f"{EXPD}/{x}" for x in os.listdir(EXPD) if x.startswith(exp)][0]; os.makedirs(f"{d}/results", exist_ok=True)
    out = {k: summarize(T) for k, T in res.items()}
    json.dump(out, open(f"{d}/results/{year}.json", "w"), indent=1, default=str)
    with gzip.open(f"{d}/results/trades_{year}.csv.gz", "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["cfg", "sym", "sig_min", "entry_min", "entry", "exit_min", "exit", "reason", "gross", "net_r", "slip"])
        for k, T in res.items():
            for t in T: w.writerow([k, t["sym"], t["sig_min"], t["entry_min"], t["entry"], t["exit_min"], t["exit"], t["reason"], round(t["gross"], 6), round(t["r"], 6), t["slip"]])
    with open(f"{d}/results/summary_{year}.txt", "w") as f:
        for k, M in out.items(): f.write(line(k, M) + "\n"); print(line(k, M), flush=True)
    return out

def topk_per_row(score, mask, rows, best="max", cooldown_h=0, extra=None):
    """For each row in `rows`, choose the best-scoring coin among mask; enforce per-coin cooldown (hours). Returns list of (row, j, score)."""
    out = []; lastrow = {}
    for k in rows:
        mk = mask[k]
        if not mk.any(): continue
        sc = np.where(mk, score[k], -np.inf if best == "max" else np.inf)
        order = np.argsort(-sc if best == "max" else sc)
        for j in order[:20]:
            if not mk[j]: break
            if cooldown_h and k - lastrow.get(j, -10**9) < cooldown_h: continue
            out.append((k, int(j), float(sc[j]))); lastrow[j] = k; break
    return out

def rolling_beta(y, x, w=720, minn=500):
    """beta of each column of y on x (vector) over rows k-w..k-1 (excludes row k). NaN-aware."""
    v = ~np.isnan(y) & ~np.isnan(x)[:, None]; X = np.where(v, x[:, None], 0.0); Y = np.where(v, y, 0.0)
    def rs(A):
        cs = np.cumsum(A, 0, dtype=np.float64); o = np.full(A.shape, np.nan); o[w + 1:] = cs[w:-1] - cs[:-w - 1]; return o
    n = rs(v.astype(np.float64)); sx = rs(X); sy = rs(Y); sxx = rs(X * X); sxy = rs(X * Y)
    cov = sxy / n - sx / n * sy / n; var = sxx / n - (sx / n) ** 2
    with np.errstate(all="ignore"): b = cov / var
    b[n < minn] = np.nan; return b

def main(exp, GRID, EXITS, signals_fn, key_fn):
    """GRID: list of (sigparams, exitname). signals_fn(year, sigparams)-> list of (sig_min, sym, rank)."""
    year = int(sys.argv[1]); cfgs = GRID if len(sys.argv) < 3 else [GRID[int(i)] for i in sys.argv[2].split(",")]
    res = {}; cache = {}
    for sp, x in cfgs:
        if sp not in cache: cache[sp] = signals_fn(year, sp)
        res[key_fn(sp, x)] = simulate(cache[sp], EXITS[x])
    return save(exp, year, res)
