"""Daily/weekly swing experiments (EXP-008, EXP-009) per criteria v1.1."""
import json, os, sys, time, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
FEE = sim.FEE
def daily(s):
    D = R.agg(R.to_hourly(sim.Sym(s)), 24); D["day"] = D["hour"] // 24; return D
def load_all():
    U = sim.universe(); out = {}
    for s in U:
        if os.path.exists(f"{sim.BARS}/{s}_5m.npz"):
            D = daily(s)
            if len(D["t"]) > 40: out[s] = D
    return U, out
def cost(qv24, stop=False): s = sim.slip(qv24); return s, s * (2 if stop else 1)
def yr(day): return dt.datetime.fromtimestamp(day * 86400, dt.timezone.utc).year

def exp008(U, DD, BTC, regime, entry_n=20, exit_n=10):
    bm = {d: c for d, c in zip(BTC["day"], BTC["c"])}; bdays = sorted(bm)
    def btc_ok(day):
        i = np.searchsorted(bdays, day, side="right") - 1
        if i < 50: return False
        cs = [bm[bdays[k]] for k in range(i - 49, i + 1)]; return bm[bdays[i]] > np.mean(cs)
    T = []
    for s, D in DD.items():
        d = D["day"]; o, h, l, c, q = D["o"], D["h"], D["l"], D["c"], D["qv"]; n = len(d); i = entry_n
        while i < n - 1:
            if d[i] - d[i - entry_n] != entry_n or q[i - entry_n:i].mean() < 1e6 or c[i] <= h[i - entry_n:i].max(): i += 1; continue
            if not sim.universe and False: pass
            m = int(d[i] + 1) * 1440
            if not R.eligible(U, s, m) or (regime and not btc_ok(d[i])): i += 1; continue
            if d[i + 1] != d[i] + 1: i += 1; continue
            e = o[i + 1]; stop = e * 0.8; j = i + 1; exit_p = None; why = "time"
            while j < n and d[j] - d[i + 1] < 120:
                if l[j] <= stop: exit_p = min(stop, o[j]); why = "stop"; break
                if j - exit_n >= 0 and c[j] < l[j - exit_n:j].min() and j + 1 < n: exit_p = o[j + 1]; j += 1; why = "trend"; break
                j += 1
            if exit_p is None: j = min(j, n - 1); exit_p = c[j]
            s1, s2 = cost(q[i]); s2 = s2 * (2 if why == "stop" else 1)
            r = exit_p * (1 - s2) * (1 - FEE) / (e * (1 + s1) * (1 + FEE)) - 1
            T.append(dict(sym=s, day=int(d[i + 1]), exit_day=int(d[j]), r=r, rank=float(c[i] / c[i - entry_n] - 1), why=why, entry=e,
                          entry_min=int(d[i + 1]) * 1440, exit_min=int(d[j]) * 1440 + 1439, stop_pct=0.2, slip=s1))
            i = j + 1
    return T

def exp009(U, DD, BTC, N, regime, look=28, seed_sims=1000):
    days = sorted(set(int(x) for D in DD.values() for x in D["day"]))
    mondays = [x for x in days if (x + 3) % 7 == 0]          # 1970-01-01 was a Thursday -> Monday: (day+3)%7==0
    idx = {s: {int(x): k for k, x in enumerate(D["day"])} for s, D in DD.items()}
    bm = {int(x): c for x, c in zip(BTC["day"], BTC["c"])}
    weeks = []
    rng = np.random.default_rng(0)
    for mo in mondays:
        nxt = mo + 7; sun = mo - 1
        if regime:
            cs = [bm[k] for k in range(sun - 49, sun + 1) if k in bm]
            if len(cs) < 45 or bm.get(sun, 0) <= np.mean(cs): weeks.append(dict(day=mo, picks=[], r=0.0, pool=[])); continue
        cand = []
        for s, D in DD.items():
            k = idx[s].get(sun); kk = idx[s].get(sun - look); k0 = idx[s].get(mo)
            if k is None or kk is None or k0 is None or k < 35: continue
            if not R.eligible(U, s, mo * 1440): continue
            if D["qv"][max(0, k - 29):k + 1].mean() < 2e6: continue
            # exit price: next Monday open, else last available close before it
            kn = idx[s].get(nxt)
            px = D["o"][kn] if kn is not None else D["c"][max(j for j in range(k0, min(k0 + 7, len(D["day"]))) if D["day"][j] < nxt)]
            s1, s2 = cost(D["qv"][k])
            r = px * (1 - s2) * (1 - FEE) / (D["o"][k0] * (1 + s1) * (1 + FEE)) - 1
            cand.append((D["c"][k] / D["c"][kk] - 1, s, r))
        cand.sort(reverse=True); picks = cand[:N]
        weeks.append(dict(day=mo, picks=[p[1] for p in picks], r=float(np.mean([p[2] for p in picks])) if picks else 0.0, pool=[c[2] for c in cand]))
    return weeks

def year_stats_weeks(W, y, N, start, seed_sims=1000):
    w = [x for x in W if yr(x["day"]) == y]
    if not w: return {}
    rs = np.array([x["r"] for x in w]); held = [x for x in w if x["picks"]]
    bal = start; peak = start; mdd = 0; stopped = False
    for x in w:
        if x["picks"]:
            if bal / N < 5: stopped = True; break
            bal *= 1 + x["r"]; peak = max(peak, bal); mdd = max(mdd, 1 - bal / peak)
    rng = np.random.default_rng(1); sims = []
    for _ in range(seed_sims):
        tot = 1.0
        for x in w:
            if x["picks"] and len(x["pool"]) >= N: tot *= 1 + np.mean(rng.choice(x["pool"], N, replace=False))
        sims.append(tot - 1)
    strat = np.prod([1 + x["r"] for x in w]) - 1
    tr = np.array([x["r"] for x in held]) if held else np.array([])
    return dict(weeks=len(w), weeks_invested=len(held), mean_week_pct=round(tr.mean() * 100, 2) if len(tr) else None,
                win_weeks_pct=round((tr > 0).mean() * 100, 1) if len(tr) else None, compounded_pct=round(strat * 100, 1),
                baseline_p95_pct=round(np.percentile(sims, 95) * 100, 1), baseline_median_pct=round(np.median(sims) * 100, 1),
                strategy_percentile=round((np.array(sims) < strat).mean() * 100, 1), account_end=round(bal, 2), account_halted=stopped, max_dd_pct=round(mdd * 100, 1))

if __name__ == "__main__":
    t0 = time.time(); U, DD = load_all(); BTC = DD["BTCUSDT"]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bh = {y: round((BTC["c"][[yr(x) == y for x in BTC["day"]]][-1] / BTC["o"][[yr(x) == y for x in BTC["day"]]][0] - 1) * 100, 1) for y in (2023, 2024, 2025)}
    print("BTC buy&hold %:", bh)
    res8 = {}
    for name, reg in (("A_no_regime", False), ("B_btc_above_ma50", True)):
        T = exp008(U, DD, BTC, reg); res8[name] = {}
        for y in (2023, 2024, 2025):
            Ty = [t for t in T if yr(t["day"]) == y]; M = sim.metrics([t["r"] for t in Ty])
            a7 = sim.account([dict(t) for t in Ty], 7.0, U); a7.pop("curve"); a37 = sim.account_multi([dict(t) for t in Ty], 37.0, 5, U)
            M["account_7usdt"] = a7; M["account_37usdt_5pos"] = a37; M["exits"] = {k: sum(1 for t in Ty if t["why"] == k) for k in ("trend", "stop", "time")}
            res8[name][y] = M; print("EXP-008", name, y, "n", M["n"], "mean%", M.get("mean_pct"), "pf", M.get("pf"), "win", M.get("win_pct"), "ci", M.get("ci95_mean_pct"), "7->", a7["end"], "37(5pos)->", a37["end"])
    json.dump(dict(btc_buy_hold_pct=bh, results=res8), open(f"{root}/experiments/EXP-008_trend_following_daily/results.json", "w"), indent=1, default=str)
    res9 = {}
    for N in (1, 3):
        for reg in (False, True):
            W = exp009(U, DD, BTC, N, reg); key = f"N{N}_{'regime' if reg else 'no_regime'}"; res9[key] = {}
            for y in (2023, 2024, 2025):
                st = {"7usdt": year_stats_weeks(W, y, N, 7.0)} if N == 1 else {}
                st["37usdt"] = year_stats_weeks(W, y, N, 37.0); res9[key][y] = st
                print("EXP-009", key, y, json.dumps(st["37usdt"]), ("7usdt end " + str(st["7usdt"]["account_end"])) if N == 1 else "")
    json.dump(dict(btc_buy_hold_pct=bh, results=res9), open(f"{root}/experiments/EXP-009_weekly_momentum_rotation/results.json", "w"), indent=1)
    print("sec", round(time.time() - t0))
