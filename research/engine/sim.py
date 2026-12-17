"""Execution-realistic simulator implementing ACCEPTANCE_CRITERIA.md v1 §A.
Data: DATA_ROOT/bars/SYM_1m.npy (+_meta.json) and SYM_5m.npz produced by derive.py.
All times are integer UTC minutes since epoch unless stated."""
import csv, json, os, re, datetime as dt
import numpy as np

ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "/home/claude/bd")); BARS = f"{ROOT}/bars"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FEE = 0.001                         # per side
DELAY_MIN = 2                       # manual execution delay after signal bar close
RISK_BUDGET = 0.08                  # max loss at stop incl. costs, fraction of balance
STABLE = re.compile(r"^(USDC|FDUSD|TUSD|USDP|BUSD|DAI|PAX|USDS|USDSB|AEUR|EUR|EURI|GBP|AUD|TRY|BRL|USD1|XUSD|BFUSD|UST|USTC|SUSD|PAXG)$")
LEVER = re.compile(r".+(UP|DOWN|BULL|BEAR)$")

COST_MODEL = os.environ.get("COST_MODEL", "v1")
def slip(qv24):
    """Spread + slippage per side from past-24h quote volume (USDT). v1 = criteria v1; v2 = ACCEPTANCE_CRITERIA_v2_costs.md."""
    if COST_MODEL == "v2":
        return 0.0002 if qv24 >= 50e6 else 0.0006 if qv24 >= 10e6 else 0.0015 if qv24 >= 2e6 else 0.0022 if qv24 >= 0.5e6 else 0.003
    return 0.0003 if qv24 >= 50e6 else 0.0005 if qv24 >= 10e6 else 0.001 if qv24 >= 2e6 else 0.0025 if qv24 >= 0.5e6 else 0.005

def day_min(s):
    return int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp() // 60)

def universe():
    """Eligible pairs with their tradable windows [start, end) in minutes and exclusion windows."""
    U = {}
    for r in csv.DictReader(open(f"{REPO}/historical_universe/usdt_pairs_history.csv")):
        b = r["base"]
        if STABLE.match(b) or (LEVER.match(b) and len(b) > 4): continue
        if not r["first_trade_day"]: continue
        start = day_min(r["first_trade_day"]); end = day_min(r["last_trade_day"]) + 1440 if r["last_trade_day"] else 10**12
        excl = []
        if any(f in (r["flags"] or "") for f in ("REUSE", "DISCONTINUITY", "JUMP")):
            for g in (r["gaps"] or "").split(" | "):
                m = re.match(r"(\d{4}-\d\d-\d\d)\.\.(\d{4}-\d\d-\d\d)", g)
                if m: excl.append((day_min(m.group(1)) - 7 * 1440, day_min(m.group(2)) + 8 * 1440))
            if "JUMP" in (r["flags"] or ""): excl.append((0, 10**12))     # unknown date of jump -> exclude pair
        U[r["symbol"]] = dict(start=start, end=end, excl=excl, step=r["step_size"], min_notional=float(r["min_notional"] or 5))
    return U

class Sym:
    """Lazy access to one symbol's bars."""
    _cache = {}
    def __init__(self, s):
        self.s = s; meta = json.load(open(f"{BARS}/{s}_meta.json"))
        self.m0 = meta["start_minute"]; self.m1 = np.load(f"{BARS}/{s}_1m.npy", mmap_mode="r")
        z = np.load(f"{BARS}/{s}_5m.npz"); self.b5 = {k: z[k] for k in z.files}
        t5 = self.b5["t"] // 60000; self.t5 = t5
        cq = np.concatenate([[0.0], np.cumsum(self.b5["qv"])]); self._cq = cq
    @classmethod
    def get(cls, s):
        if s not in cls._cache:
            if len(cls._cache) > 8: cls._cache.clear()
            cls._cache[s] = Sym(s)
        return cls._cache[s]
    def qv24(self, minute):
        """Quote volume of the 24h before `minute` (5m bars fully closed before it)."""
        j = np.searchsorted(self.t5, minute - 5, side="right"); i = np.searchsorted(self.t5, minute - 1440, side="left")
        return float(self._cq[j] - self._cq[i])
    def bar(self, minute):
        k = minute - self.m0
        if k < 0 or k >= len(self.m1): return None
        return self.m1[k]

def simulate_exit(sym, signal_close_min, stop_pct, tp_pct=None, arm_pct=None, trail_pct=None, max_hold_min=1440, delay=DELAY_MIN):
    """Entry at open of the first 1m bar starting >= `delay` minutes after signal close (within 10 min), else None.
    Vectorised; equivalent to a bar-by-bar loop where the stop for bar t uses the peak up to bar t-1,
    stop is checked before target, stop fills at min(stop, open), target needs high > target."""
    S = Sym.get(sym); k0 = signal_close_min + delay - S.m0
    if k0 < 0 or k0 >= len(S.m1): return None
    W = np.asarray(S.m1[k0:k0 + 10, 0])
    ok = np.where(~np.isnan(W))[0]
    if len(ok) == 0: return None
    k0 += int(ok[0]); X = np.asarray(S.m1[k0:k0 + max_hold_min], dtype=np.float64)
    if len(X) == 0: return None
    o, h, l, c = X[:, 0], X[:, 1], X[:, 2], X[:, 3]; nan = np.isnan(o)
    e = float(o[0]); hh = np.where(nan, -np.inf, h); ll = np.where(nan, np.inf, l)
    peak_prev = np.maximum.accumulate(np.concatenate([[e], hh[:-1]])); peak_prev = np.maximum(peak_prev, e)
    stop = np.full(len(X), e * (1 - stop_pct))
    armed = np.zeros(len(X), bool)
    if arm_pct:
        armed = peak_prev >= e * (1 + arm_pct); stop = np.where(armed, np.maximum(stop, e), stop)
        if trail_pct: stop = np.where(armed, np.maximum(stop, peak_prev * (1 - trail_pct)), stop)
    hs = np.where(ll <= stop)[0]; i_s = hs[0] if len(hs) else 10**9
    i_t = 10**9
    if tp_pct:
        ht = np.where(hh > e * (1 + tp_pct))[0]; i_t = ht[0] if len(ht) else 10**9
    m = S.m0 + k0
    if i_s <= i_t and i_s < 10**9:
        return dict(entry=e, entry_min=m, exit=float(min(stop[i_s], o[i_s])), exit_min=m + int(i_s), reason="trail" if armed[i_s] else "stop")
    if i_t < 10**9:
        return dict(entry=e, entry_min=m, exit=e * (1 + tp_pct), exit_min=m + int(i_t), reason="target")
    valid = np.where(~nan)[0]; j = valid[-1]
    return dict(entry=e, entry_min=m, exit=float(c[j]), exit_min=m + len(X), reason="time")

def net(tr, sym, cost_mult=1.0, fee=FEE):
    """Net return of one trade after fees + spread/slippage (stops pay double slippage)."""
    s = slip(Sym.get(sym).qv24(tr["entry_min"])) * cost_mult
    xs = s * (2 if tr["reason"] in ("stop", "trail") else 1)
    buy = tr["entry"] * (1 + s); sell = tr["exit"] * (1 - xs)
    return (sell * (1 - fee * cost_mult)) / (buy * (1 + fee * cost_mult)) - 1, s

def account(trades, start=7.0, universe_info=None):
    """trades: list of dicts with sym, entry_min, exit_min, entry, stop_pct, r (net). One position at a time, whole balance.
    Applies LOT_SIZE rounding, min notional and the 8 % risk budget. Returns summary + log of skipped trades."""
    bal = start; free = -1; peak = start; mdd = 0; taken = 0; skipped = {"busy": 0, "notional": 0, "risk": 0}; curve = []
    for t in sorted(trades, key=lambda x: (x["entry_min"], -x.get("rank", 0))):
        if t["entry_min"] < free: skipped["busy"] += 1; continue
        info = (universe_info or {}).get(t["sym"], {}); mn = max(5.0, info.get("min_notional", 5.0)); step = float(info.get("step") or 0)   # min notional >= 5: historical filters unknown
        qty = bal * (1 - FEE) / t["entry"]
        if step > 0: qty = np.floor(qty / step) * step
        notional = qty * t["entry"]
        if notional < mn: skipped["notional"] += 1; continue
        worst = t["stop_pct"] + 2 * FEE + 3 * t.get("slip", 0.001)
        if worst > RISK_BUDGET: skipped["risk"] += 1; continue
        bal = bal - notional + notional * (1 + t["r"]); taken += 1; free = t["exit_min"] + 1
        peak = max(peak, bal); mdd = max(mdd, 1 - bal / peak); curve.append((t["exit_min"], bal))
    return dict(end=round(bal, 4), trades=taken, max_dd=round(mdd * 100, 1), skipped=skipped, curve=curve)

def metrics(r):
    r = np.asarray(r, float)
    if len(r) == 0: return dict(n=0)
    w = r[r > 0]; l = r[r <= 0]; pf = w.sum() / max(-l.sum(), 1e-12)
    cons = mx = 0
    for x in r:
        cons = cons + 1 if x <= 0 else 0; mx = max(mx, cons)
    rng = np.random.default_rng(0); ch = max(1, min(10000, int(2e7 // len(r))))
    bs = np.concatenate([rng.choice(r, (ch, len(r))).mean(1) for _ in range(-(-10000 // ch))])[:10000]
    srt = np.sort(r)[::-1]
    return dict(n=len(r), mean_pct=round(r.mean() * 100, 3), median_pct=round(np.median(r) * 100, 3), win_pct=round(len(w) / len(r) * 100, 1),
                avg_win_pct=round(w.mean() * 100, 2) if len(w) else 0, avg_loss_pct=round(l.mean() * 100, 2) if len(l) else 0,
                pf=round(pf, 3), ci95_mean_pct=[round(np.percentile(bs, 2.5) * 100, 3), round(np.percentile(bs, 97.5) * 100, 3)],
                max_consec_losses=mx, mean_ex_top5_pct=round(srt[5:].mean() * 100, 3) if len(r) > 5 else None)

def account_multi(trades, start=37.0, slots=5, universe_info=None):
    """Bigger account split into `slots` equal positions (each >= min notional). A new trade takes a free slot sized
    balance/slots (re-computed at entry). Same notional/step/risk rules as account(). Concurrent positions allowed."""
    cash = start; open_pos = []; peak = start; mdd = 0; taken = 0; skipped = {"full": 0, "notional": 0, "risk": 0, "same_coin": 0}
    def equity(): return cash + sum(p["val"] for p in open_pos)
    for t in sorted(trades, key=lambda x: (x["entry_min"], -x.get("rank", 0))):
        for p in [p for p in open_pos if p["exit_min"] < t["entry_min"]]:
            cash += p["val"] * (1 + p["r"]); open_pos.remove(p); eq = equity(); peak = max(peak, eq); mdd = max(mdd, 1 - eq / peak)
        if len(open_pos) >= slots: skipped["full"] += 1; continue
        if any(p["sym"] == t["sym"] for p in open_pos): skipped["same_coin"] += 1; continue
        info = (universe_info or {}).get(t["sym"], {}); mn = max(5.0, info.get("min_notional", 5.0)); step = float(info.get("step") or 0)
        size = min(cash, equity() / slots); qty = size * (1 - FEE) / t["entry"]
        if step > 0: qty = np.floor(qty / step) * step
        notional = qty * t["entry"]
        if notional < mn: skipped["notional"] += 1; continue
        if t["stop_pct"] + 2 * FEE + 3 * t.get("slip", 0.001) > RISK_BUDGET: skipped["risk"] += 1; continue
        cash -= notional; open_pos.append(dict(sym=t["sym"], val=notional, r=t["r"], exit_min=t["exit_min"])); taken += 1
    for p in open_pos: cash += p["val"] * (1 + p["r"])
    return dict(end=round(cash, 2), trades=taken, max_dd=round(mdd * 100, 1), skipped=skipped)
