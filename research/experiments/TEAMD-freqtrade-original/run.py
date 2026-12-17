"""TEAMD: run ORIGINAL freqtrade-strategies code (unmodified) on local OHLCV, simulate trades per spec.md.
Usage: python run.py [--workers 2] [--only A,B] [--pairs N] [--validate]
Research/backtest only. No exchange connection, no keys, no orders."""
import os, sys, json, time, math, argparse, logging, warnings, traceback, gc
from pathlib import Path
from datetime import datetime, timezone
import numpy as np, pandas as pd

os.environ.setdefault("DATA_ROOT", "/home/claude/bd")
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, "/home/claude/crypto-bot/research/engine")
import sim  # noqa: E402  (read-only use: slip tiers, qv24, net)
import math as _math, numpy.lib as _npl
if not hasattr(_npl, "math"): _npl.math = _math   # env shim: GodStra.py does `from numpy.lib import math` (removed in numpy 2); file untouched
FORCE_FAST = {"FixedRiskRewardLoss"}
CONFIG_TF = {"FixedRiskRewardLoss": "5m"}   # strategy defines no timeframe -> freqtrade takes it from config; we use 5m

FT = Path("/home/claude/ft"); UD = FT / "user_data"; DATA = UD / "data" / "binance"
STRAT_DIR = UD / "strategies"
PAIRS = json.load(open(FT / "pairs.json"))
RES = HERE / "results"; (RES / "trades").mkdir(parents=True, exist_ok=True); (RES / "summary").mkdir(exist_ok=True)
F = 0.001  # freqtrade's fee for its internal profit ratios (Binance 0.1 %)
YEARS = {"2023": ("2023-01-01", "2024-01-01"), "2024": ("2024-01-01", "2025-01-01"),
         "2025": ("2025-01-01", "2026-01-01"), "2026": ("2026-01-01", "2026-12-01")}
SKIP = {"DoesNothingStrategy": "does nothing (no signals, ROI 100000)",
        "AlmgrenChrissStrategy": "execution-algo example: adjust_trade_position/custom_stake_amount/can_short (position adjustment not simulated)",
        "TWAPStrategy": "execution-algo example: adjust_trade_position/custom_stake_amount/can_short (position adjustment not simulated)"}
TFMIN = {"1m": 1, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "4h": 240, "12h": 720, "1d": 1440}


# ---------------------------------------------------------------- data
def _fill(df, tf, pair):
    from freqtrade.data.converter import ohlcv_fill_up_missing_data
    return ohlcv_fill_up_missing_data(df, tf, pair)

def _resample(df, rule):
    r = df.set_index("date").resample(rule, origin="epoch").agg(
        dict(open="first", high="max", low="min", close="last", volume="sum")).dropna().reset_index()
    return r

def load_1m(base):
    sym = f"{base}USDT"; meta = json.load(open(f"/home/claude/bd/bars/{sym}_meta.json"))
    a = np.asarray(np.load(f"/home/claude/bd/bars/{sym}_1m.npy", mmap_mode="r"), dtype=np.float64)
    m0 = meta["start_minute"]; n = len(a)
    mins = m0 + np.arange(n)
    d5 = pd.read_feather(DATA / f"{base}_USDT-5m.feather")
    t5 = d5["date"].values.astype("datetime64[m]").astype(np.int64)
    v5 = d5["volume"].to_numpy()
    j = np.searchsorted(t5, (mins // 5) * 5)
    jj = np.clip(j, 0, len(t5) - 1); vol = np.where((j < len(t5)) & (t5[jj] == (mins // 5) * 5), v5[jj] / 5.0, 0.0)
    df = pd.DataFrame(dict(date=pd.to_datetime(mins * 60, unit="s", utc=True), open=a[:, 0], high=a[:, 1], low=a[:, 2], close=a[:, 3], volume=vol))
    df = df[~np.isnan(a[:, 3])]
    df = df[(df.date >= "2023-01-01") & (df.date < "2026-12-01")].reset_index(drop=True)
    del a
    return _fill(df, "1m", f"{base}/USDT")

def load_tf(pair, tf):
    pair = pair.split(":")[0]; base, quote = pair.split("/")
    if quote == "BTC":  # synthesised cross (only ETH/BTC for multi_tf)
        a = load_tf(f"{base}/USDT", tf); b = load_tf("BTC/USDT", tf)
        m = a.merge(b, on="date", suffixes=("", "_b"))
        out = pd.DataFrame(dict(date=m.date, open=m.open / m.open_b, high=m.high / m.low_b, low=m.low / m.high_b,
                                close=m.close / m.close_b, volume=m.volume))
        out["high"] = np.maximum(out[["open", "close"]].max(axis=1), m.high / m.close_b)   # approximate cross high/low
        out["low"] = np.minimum(out[["open", "close"]].min(axis=1), m.low / m.close_b)
        return out
    if tf == "1m": return load_1m(base)
    if tf in ("5m", "15m", "1h", "4h", "1d"):
        df = pd.read_feather(DATA / f"{base}_USDT-{tf}.feather")
    elif tf == "30m": df = _resample(pd.read_feather(DATA / f"{base}_USDT-5m.feather"), "30min")
    elif tf == "12h": df = _resample(pd.read_feather(DATA / f"{base}_USDT-1h.feather"), "12h")
    else: raise ValueError(f"timeframe {tf} not available")
    df["date"] = df["date"].astype("datetime64[ns, UTC]")
    return _fill(df, tf, pair)


class StubDP:
    """Minimal offline DataProvider: serves local data, backtest runmode, sliced analyzed df for callbacks."""
    def __init__(self):
        from freqtrade.enums import RunMode
        self.runmode = RunMode.BACKTEST; self._cache = {}; self._an = None; self._idx = 0
    def current_whitelist(self): return list(PAIRS)
    def market(self, pair):
        p = pair.split(":")[0]; b, q = p.split("/"); return {"symbol": p, "base": b, "quote": q, "settle": None}
    def get_pair_dataframe(self, pair, timeframe=None, candle_type=""):
        k = (pair.split(":")[0], timeframe)
        if k not in self._cache:
            if len(self._cache) > 6: self._cache.clear()
            self._cache[k] = load_tf(*k)
        return self._cache[k].copy()
    historic_ohlcv = get_pair_dataframe
    def ohlcv(self, pair, timeframe=None, copy=True, candle_type=""): return self.get_pair_dataframe(pair, timeframe)
    def get_analyzed_dataframe(self, pair, timeframe):
        lo = max(0, self._idx - 1500)
        return self._an.iloc[lo:self._idx], self._an["date"].iloc[self._idx - 1] if self._idx > 0 else None
    def get_funding_rate_timeframe(self): return "8h"


def load_strategy(name):
    from freqtrade.resolvers import StrategyResolver
    from freqtrade.enums import RunMode
    cfg = {"strategy": name, "strategy_path": str(STRAT_DIR), "recursive_strategy_search": True,
           "user_data_dir": UD, "datadir": DATA, "runmode": RunMode.BACKTEST, "stake_currency": "USDT",
           "dry_run": True, "exchange": {"name": "binance", "pair_whitelist": PAIRS, "pair_blacklist": []},
           "trading_mode": "spot", "margin_mode": "", "candle_type_def": "spot", "dataformat_ohlcv": "feather",
           "max_open_trades": -1, "stake_amount": "unlimited", "timeframe": None}
    cfg.pop("timeframe")
    if name in CONFIG_TF: cfg["timeframe"] = CONFIG_TF[name]
    if name == "multi_tf":
        # freqtrade's resolver pre-filters files by the text "class multi_tf(" but the file says "class multi_tf (IStrategy)",
        # so freqtrade itself cannot find it. Make only that text pre-check see the space-less form; the module is still
        # imported from the unmodified file by freqtrade's own loader.
        import pathlib
        _rt = pathlib.Path.read_text
        def _read_text(self, *a, **k):
            x = _rt(self, *a, **k)
            return x.replace("class multi_tf (", "class multi_tf(") if self.name == "multi_tf.py" else x
        pathlib.Path.read_text = _read_text
        try: s = StrategyResolver.load_strategy(cfg)
        finally: pathlib.Path.read_text = _rt
    else:
        s = StrategyResolver.load_strategy(cfg)
    s.dp = StubDP()
    s.ft_bot_start()
    return s


# ---------------------------------------------------------------- simulation
def prof(rate, E):
    return rate * (1 - F) / (E * (1 + F)) - 1

class MockTrade:
    """Stand-in for freqtrade Trade inside custom callbacks (spot long, leverage 1)."""
    def __init__(self, pair, E, t_open, tag):
        self.pair = pair; self.open_rate = E; self.open_date_utc = t_open; self.open_date = t_open.replace(tzinfo=None)
        self.is_short = False; self.leverage = 1.0; self.enter_tag = tag; self.amount = 1.0; self.stake_amount = E
        self.trade_direction = "long"; self.is_open = True; self.nr_of_successful_entries = 1; self.fee_open = F; self.fee_close = F
        self.stop_loss = None; self.initial_stop_loss = None; self.stop_loss_pct = None; self.max_rate = E; self.min_rate = E
        self.exchange = "binance"; self.id = 0; self.orders = []; self.has_open_orders = False
    def calc_profit_ratio(self, rate=None, *a, **k): return prof(rate, self.open_rate)
    def calc_profit(self, rate=None, *a, **k): return rate * (1 - F) - self.open_rate * (1 + F)

class Params:
    def __init__(self, s):
        from freqtrade.strategy import IStrategy
        self.tf = s.timeframe; self.tfm = TFMIN[s.timeframe]; self.sl = abs(s.stoploss)
        keys = sorted(int(k) for k in s.minimal_roi); self.roi_k = np.array(keys, float)
        self.roi_v = np.array([s.minimal_roi[k] for k in keys], float)
        self.trail = bool(s.trailing_stop); self.tpos = s.trailing_stop_positive; self.toff = s.trailing_stop_positive_offset or 0.0
        self.tonly = bool(s.trailing_only_offset_is_reached)
        self.use_exit = bool(s.use_exit_signal); self.epo = bool(s.exit_profit_only); self.epoff = s.exit_profit_offset or 0.0
        self.ign_roi = bool(s.ignore_roi_if_entry_signal); self.startup = int(s.startup_candle_count or 0)
        self.custom_sl = bool(s.use_custom_stoploss)
        self.custom_exit = type(s).custom_exit is not IStrategy.custom_exit
        self.confirm = type(s).confirm_trade_entry is not IStrategy.confirm_trade_entry
        self.slow = self.custom_sl or self.custom_exit or self.confirm
        self.custom_roi = bool(getattr(s, "use_custom_roi", False))

def roi_at(P, dur):
    if len(P.roi_k) == 0:   # no minimal_roi defined -> freqtrade never exits on ROI
        z = np.zeros(len(dur)); return np.zeros(len(dur), bool), z, z
    i = np.searchsorted(P.roi_k, dur, side="right") - 1
    ok = i >= 0; ii = np.clip(i, 0, len(P.roi_k) - 1)
    return ok, P.roi_v[ii], P.roi_k[ii]

def trade_fast(P, k0, o, h, l, c, mins, enter, exs):
    """Vectorised exit search for one trade entered at open of candle k0. Returns (j, price, reason)."""
    N = len(o); E = o[k0]; S0 = E * (1 - P.sl); W = 256
    while True:
        e = min(N, k0 + W); sl_ = slice(k0, e); m = e - k0
        oo, hh, ll = o[sl_], h[sl_], l[sl_]
        # 1 exit signal at open
        sig = np.zeros(m, bool)
        if P.use_exit:
            sig = exs[sl_] & ~enter[sl_]
            if P.epo: sig &= prof(oo, E) > P.epoff
        # 2 stop / trailing
        if P.trail:
            bp = prof(hh, E)
            val = np.where((P.tpos is not None) & (bp > P.toff), P.tpos if P.tpos is not None else 0.0, -P.sl)
            cand = hh * (1 - np.abs(val))
            if P.tonly: cand = np.where(bp < P.toff, -np.inf, cand)
            post = np.maximum(S0, np.maximum.accumulate(cand))
            pre = np.concatenate([[S0], post[:-1]])
        else:
            pre = post = np.full(m, S0)
        hit_pre = pre >= ll; hit = post >= ll
        # 3 ROI
        dur = (mins[sl_] - mins[k0]).astype(float)
        ok, rv, rk = roi_at(P, dur)
        roi = ok & (prof(hh, E) > rv)
        if P.ign_roi: roi &= ~enter[sl_]
        cands = [np.argmax(x) if x.any() else 10**9 for x in (sig, hit, roi)]
        j = min(cands)
        if j < 10**9:
            k = k0 + j
            if cands[0] == j: return k, o[k], "exit_signal"
            if cands[1] == j:
                trailing = post[j] != S0
                if hit_pre[j]:
                    st = pre[j]; trailing = st != S0
                    px = o[k] if st > h[k] else min(st, o[k])
                elif j == 0 and trailing:   # freqtrade worst case for trailing on the entry candle
                    if P.tonly and P.toff and P.tpos: px = max(l[k], o[k] * (1 + P.toff - P.tpos))
                    else: px = max(l[k], o[k] * (1 - abs(val[0])))
                else: px = post[j]
                return k, px, "trail" if trailing else "stop"
            cr = E * (1 + F) * (1 + rv[j]) / (1 - F)
            if dur[j] > 0 and dur[j] == rk[j] and rk[j] % P.tfm == 0 and o[k] > cr: px = o[k]
            else: px = min(max(cr, l[k]), h[k])
            return k, px, "roi"
        if e >= N: return N - 1, c[N - 1], "force_exit"
        W *= 4

def trade_slow(P, s, dp, pair, k0, o, h, l, c, mins, enter, exs, dates, tag):
    """Candle-by-candle loop calling the strategy's own custom_stoploss / custom_exit (freqtrade order)."""
    from freqtrade.strategy.strategy_wrapper import strategy_safe_wrapper
    N = len(o); E = o[k0]; S0 = E * (1 - P.sl); stop = S0
    tr = MockTrade(pair, E, dates[k0], tag); tr.stop_loss = S0; tr.initial_stop_loss = S0; tr.stop_loss_pct = -P.sl
    csl = strategy_safe_wrapper(s.custom_stoploss, default_retval=None, supress_error=True)
    cex = strategy_safe_wrapper(s.custom_exit, default_retval=False)
    for k in range(k0, N):
        j = k - k0; dp._idx = k; now = dates[k]
        tr.max_rate = max(tr.max_rate, h[k]); tr.min_rate = min(tr.min_rate, l[k])
        # exit signal / custom exit (evaluated at open)
        if P.use_exit:
            if exs[k] and not enter[k]:
                if not P.epo or prof(o[k], E) > P.epoff: return k, o[k], "exit_signal"
            elif P.custom_exit:
                r = cex(pair=pair, trade=tr, current_time=now, current_rate=o[k], current_profit=prof(o[k], E))
                if r: return k, o[k], "custom_exit"
        pre = stop; val_used = -P.sl
        if stop < l[k]:
            bp = prof(h[k], E)
            if P.custom_sl:
                v = csl(pair=pair, trade=tr, current_time=now, current_rate=h[k], current_profit=bp, after_fill=False)
                if v and not (math.isnan(v) or math.isinf(v)):
                    stop = max(stop, h[k] * (1 - abs(v))); val_used = v
            if P.trail and not (P.tonly and bp < P.toff):
                v = P.tpos if (P.tpos is not None and bp > P.toff) else -P.sl
                stop = max(stop, h[k] * (1 - abs(v))); val_used = v
            tr.stop_loss = stop
        if stop >= l[k]:
            trailing = stop != S0
            if pre >= l[k]: px = o[k] if pre > h[k] else min(pre, o[k])
            elif j == 0 and trailing and P.trail and not P.custom_sl:
                if P.tonly and P.toff and P.tpos: px = max(l[k], o[k] * (1 + P.toff - P.tpos))
                else: px = max(l[k], o[k] * (1 - abs(val_used)))
            else: px = stop
            return k, px, "trail" if trailing else "stop"
        dur = mins[k] - mins[k0]
        ok, rv, rk = roi_at(P, np.array([dur], float))
        if ok[0] and prof(h[k], E) > rv[0] and not (P.ign_roi and enter[k]):
            cr = E * (1 + F) * (1 + rv[0]) / (1 - F)
            px = o[k] if (dur > 0 and dur == rk[0] and rk[0] % P.tfm == 0 and o[k] > cr) else min(max(cr, l[k]), h[k])
            return k, px, "roi"
    return N - 1, c[N - 1], "force_exit"

def sim_pair(P, s, pair, an, force_slow=False):
    """an: analyzed dataframe (unshifted). Returns list of trades."""
    o = an["open"].to_numpy(float); h = an["high"].to_numpy(float); l = an["low"].to_numpy(float); c = an["close"].to_numpy(float)
    mins = an["date"].values.astype("datetime64[m]").astype(np.int64)
    el = an["enter_long"].fillna(0).to_numpy() if "enter_long" in an else np.zeros(len(an))
    xl = an["exit_long"].fillna(0).to_numpy() if "exit_long" in an else np.zeros(len(an))
    enter = np.concatenate([[False], el[:-1] == 1]); exs = np.concatenate([[False], xl[:-1] == 1])   # freqtrade shift(1)
    tags = an["enter_tag"].shift(1).to_numpy() if "enter_tag" in an else [None] * len(an)
    N = len(o); first = P.startup + 1
    cand = np.flatnonzero(enter & ~exs); cand = cand[(cand >= first) & (cand < N - 1)]
    slow = P.slow or force_slow; trades = []; free = 0
    dates = an["date"].dt.to_pydatetime() if slow else None
    if slow: s.dp._an = an
    for k0 in cand:
        if k0 < free: continue
        if P.confirm:
            from freqtrade.strategy.strategy_wrapper import strategy_safe_wrapper
            s.dp._idx = k0
            okc = strategy_safe_wrapper(s.confirm_trade_entry, default_retval=True)(
                pair=pair, order_type="limit", amount=1.0, rate=o[k0], time_in_force="GTC", current_time=dates[k0],
                entry_tag=tags[k0], side="long")
            if not okc: continue
        if slow: j, px, why = trade_slow(P, s, s.dp, pair, k0, o, h, l, c, mins, enter, exs, dates, tags[k0])
        else: j, px, why = trade_fast(P, k0, o, h, l, c, mins, enter, exs)
        trades.append((pair, int(mins[k0]), int(mins[j]), float(o[k0]), float(px), why))
        free = j + 1
    return trades


# ---------------------------------------------------------------- evaluation
UNIV = None
def excluded(sym, minute):
    global UNIV
    if UNIV is None:
        try: UNIV = sim.universe()
        except Exception: UNIV = {}
    u = UNIV.get(sym)
    return bool(u) and any(a <= minute < b for a, b in u["excl"])

def add_costs(df):
    nets, slips, gross = [], [], []
    for r in df.itertuples():
        sym = r.pair.replace("/", "")
        tr = dict(entry=r.entry, exit=r.exit, entry_min=r.entry_min, reason=r.reason)
        n, sp = sim.net(tr, sym); nets.append(n); slips.append(sp); gross.append(r.exit / r.entry - 1)
    df["gross"] = gross; df["net"] = nets; df["slip"] = slips
    return df

def ymetrics(t, tfm):
    if len(t) == 0: return dict(n=0)
    t = t.sort_values(["entry_min", "rank"]); r = t["net"].to_numpy(); g = t["gross"].to_numpy()
    w = r[r > 0]; ls = r[r <= 0]; cons = mx = 0
    for x in r:
        cons = cons + 1 if x <= 0 else 0; mx = max(mx, cons)
    # 7 USDT one-position account
    bal = 7.0; free = -1; taken = 0; stopped = False
    for x in t.itertuples():
        if bal < 5: stopped = True; break
        if x.entry_min < free: continue
        bal *= 1 + x.net; taken += 1; free = x.exit_min + (0 if x.reason in ("exit_signal", "custom_exit") else tfm) + (1 if x.reason in ("exit_signal", "custom_exit") else 0)
    return dict(n=len(r), gross_mean_pct=round(g.mean() * 100, 3), net_mean_pct=round(r.mean() * 100, 3),
                win_pct=round(len(w) / len(r) * 100, 1), pf=(round(w.sum() / -ls.sum(), 3) if ls.sum() < 0 else float("inf")), max_consec_losses=mx,
                acct_end=round(bal, 3), acct_trades=taken, acct_stopped_below5=stopped or bal < 5,
                reasons=t["reason"].value_counts().to_dict())

def evaluate(name, tr, tfm):
    rank = {p: i for i, p in enumerate(PAIRS)}
    tr["rank"] = tr["pair"].map(rank)
    out = {}
    for y, (a, b) in YEARS.items():
        ma = sim.day_min(a); mb = sim.day_min(b)
        out[y] = ymetrics(tr[(tr.entry_min >= ma) & (tr.entry_min < mb)], tfm)
    ok = all(out[y].get("n", 0) >= 30 and out[y]["net_mean_pct"] > 0 and out[y]["pf"] >= 1.1 for y in ("2023", "2024", "2025"))
    out["pass"] = ok
    return out


def run_strategy(name, npairs=None, force_slow=False, tag=""):
    t0 = time.time(); summ = dict(strategy=name, loaded=False)
    logging.disable(logging.CRITICAL)
    try:
        s = load_strategy(name); P = Params(s)
        if name in FORCE_FAST: P.slow = False   # verified identical to the callback path on 3 pairs (custom_stoploss always errors -> ignored)
        summ.update(loaded=True, timeframe=s.timeframe, stoploss=s.stoploss, minimal_roi={int(k): v for k, v in s.minimal_roi.items()},
                    trailing=[P.trail, P.tpos, P.toff, P.tonly], use_exit_signal=P.use_exit, exit_profit_only=P.epo,
                    ignore_roi_if_entry_signal=P.ign_roi, startup_candle_count=P.startup, custom_stoploss=P.custom_sl,
                    custom_exit=P.custom_exit, confirm_trade_entry=P.confirm, path="slow" if (P.slow or force_slow) else "fast")
        if P.custom_roi: summ["note"] = "use_custom_roi set but not simulated"
    except Exception as e:
        summ["error"] = f"load: {type(e).__name__}: {e}"; summ["tb"] = traceback.format_exc()[-1500:]
        json.dump(summ, open(RES / "summary" / f"{name}{tag}.json", "w"), indent=1, default=str); return summ
    allt = []; errs = {}; nsig = 0; pairs = PAIRS[:npairs] if npairs else PAIRS
    for pair in pairs:
        try:
            df = load_tf(pair, s.timeframe)
            md = {"pair": pair}
            an = s.advise_indicators(df, md)
            an = s.ft_advise_signals(an, md)
            nsig += int((an.get("enter_long", pd.Series(dtype=float)) == 1).sum())
            allt += sim_pair(P, s, pair, an, force_slow)
            del df, an
        except Exception as e:
            errs[pair] = f"{type(e).__name__}: {str(e)[:200]}"
            if len(errs) == 1: summ["first_tb"] = traceback.format_exc()[-1500:]
        gc.collect()
    summ["pair_errors"] = errs; summ["n_pairs_ok"] = len(pairs) - len(errs); summ["n_entry_signals"] = nsig
    tr = pd.DataFrame(allt, columns=["pair", "entry_min", "exit_min", "entry", "exit", "reason"])
    if len(tr):
        tr["excluded"] = [excluded(p.replace("/", ""), m) for p, m in zip(tr.pair, tr.entry_min)]
        summ["n_excluded_universe_flags"] = int(tr.excluded.sum()); tr = tr[~tr.excluded].drop(columns="excluded").reset_index(drop=True)
        tr = add_costs(tr)
        tr.to_csv(RES / "trades" / f"{name}{tag}.csv.gz", index=False)
        summ["years"] = evaluate(name, tr, P.tfm)
    else:
        summ["years"] = {}
    summ["seconds"] = round(time.time() - t0, 1)
    json.dump(summ, open(RES / "summary" / f"{name}{tag}.json", "w"), indent=1, default=str)
    return summ

def _worker(args):
    name, npairs = args
    try:
        r = run_strategy(name, npairs)
        y = r.get("years", {})
        msg = " ".join(f"{k}:{v.get('n')}/{v.get('net_mean_pct')}/{v.get('pf')}" for k, v in y.items() if isinstance(v, dict))
        return f"{name}: loaded={r.get('loaded')} {r.get('error','')} {msg} pass={y.get('pass')} t={r.get('seconds')}s errs={len(r.get('pair_errors',{}))}"
    except Exception as e:
        return f"{name}: CRASH {e}"

def all_names():
    import glob
    return sorted(Path(f).stem for f in glob.glob(str(STRAT_DIR / "*.py")))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2); ap.add_argument("--only", default="")
    ap.add_argument("--pairs", type=int, default=0); ap.add_argument("--validate", default="")
    a = ap.parse_args()
    if a.validate:   # fast path vs slow (callback loop) path must give identical trades
        for nm in a.validate.split(","):
            r1 = run_strategy(nm, 6, False, "_vfast"); r2 = run_strategy(nm, 6, True, "_vslow")
            t1 = pd.read_csv(RES / "trades" / f"{nm}_vfast.csv.gz"); t2 = pd.read_csv(RES / "trades" / f"{nm}_vslow.csv.gz")
            same = len(t1) == len(t2) and (t1[["entry_min", "exit_min", "reason"]].values == t2[["entry_min", "exit_min", "reason"]].values).all() \
                and np.allclose(t1.exit, t2.exit, rtol=1e-9)
            print(nm, "fast", len(t1), "slow", len(t2), "IDENTICAL" if same else "DIFFERENT", flush=True)
        sys.exit()
    names = [n for n in (a.only.split(",") if a.only else all_names()) if n]
    for n in names:
        if n in SKIP:
            json.dump(dict(strategy=n, loaded=None, skipped=SKIP[n]), open(RES / "summary" / f"{n}.json", "w"), indent=1)
    names = [n for n in names if n not in SKIP]
    # 1m strategies last (heaviest)
    one_m = {"BinHV45", "CCIStrategy", "Low_BB", "ReinforcedSmoothScalp", "Scalp", "SmoothScalp"}
    names = [n for n in names if n not in one_m] + [n for n in names if n in one_m]
    from multiprocessing import get_context
    with get_context("spawn").Pool(a.workers, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_worker, [(n, a.pairs or None) for n in names]):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
