"""EXP-019: spot entries from futures positioning (5m metrics). Usage: python3 positioning.py YEAR [A|B] [configs...]"""
import gzip, os, sys, json, numpy as np, pandas as pd, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
MET = f"{sim.ROOT}/metrics"; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(s, y):
    f = f"{MET}/{s}_{y}.csv.gz"
    if not os.path.exists(f): return None
    d = pd.read_csv(f)
    if d.empty: return None
    d["m"] = (pd.to_datetime(d.create_time) - pd.Timestamp("1970-01-01")) // pd.Timedelta(minutes=1)
    for c in ("oi", "top_pos_ls", "global_ls"): d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["oi", "global_ls"]).drop_duplicates("m").sort_values("m").reset_index(drop=True)
    return d
def sigs(s, d, fam, th, lo, hi, U):
    S = sim.Sym.get(s); out = []; last = -10**12
    g = d.global_ls.values; oi = d.oi.values; tp = d.top_pos_ls.values; m = d.m.values; n = len(d)
    contig48 = np.zeros(n, bool); contig48[48:] = (m[48:] - m[:-48]) == 240
    if fam == "A":
        p10 = pd.Series(g).shift(1).rolling(2016, min_periods=1500).quantile(0.10).values
        oig = np.full(n, np.nan); oig[48:] = oi[48:] / oi[:-48] - 1
        cand = np.where(contig48 & (g <= p10) & (oig >= th))[0]
    else:
        tpg = np.full(n, np.nan); tpg[48:] = tp[48:] / tp[:-48] - 1; gg = np.full(n, np.nan); gg[48:] = g[48:] / g[:-48] - 1
        cand = np.where(contig48 & (tpg >= th) & (gg <= -0.05))[0]
    t5 = S.t5; c5 = S.b5["c"]
    for i in cand:
        t = int(m[i])
        if not (lo <= t < hi) or t - last < 1440 or not R.eligible(U, s, t) or S.qv24(t) < 1e6: continue
        if fam == "A":
            j = np.searchsorted(t5, t - 5, side="right") - 1; k = np.searchsorted(t5, t - 65, side="right") - 1
            if j < 0 or k < 0 or t5[j] < t - 10 or not (c5[j] / c5[k] - 1 >= 0.01): continue
        out.append(t); last = t
    return out
if __name__ == "__main__":
    y = int(sys.argv[1]); fams = sys.argv[2].split(",") if len(sys.argv) > 2 else ["A", "B"]
    U = sim.universe(); lo, hi = R.ymin(y), R.ymin(y + 1)
    syms = sorted({f.rsplit("_", 1)[0] for f in os.listdir(MET) if f.endswith(f"_{y}.csv.gz")} & set(U))
    grid = {"A": [0.05, 0.10], "B": [0.10, 0.20]}; res = {}
    for fam in fams:
        cache = {th: [] for th in grid[fam]}
        for s in syms:
            d = load(s, y)
            if d is None or not os.path.exists(f"{sim.BARS}/{s}_5m.npz"): continue
            for th in grid[fam]: cache[th] += [(t, s) for t in sigs(s, d, fam, th, lo, hi, U)]
        for th in grid[fam]:
            for ex in ("E9", "E1"):
                T = []
                for t, s in cache[th]:
                    tr = sim.simulate_exit(s, t, **R.EXITS[ex])
                    if tr: r_, sl = sim.net(tr, s); T.append(dict(sym=s, r=r_, gross=tr["exit"] / tr["entry"] - 1, entry_min=tr["entry_min"], exit_min=tr["exit_min"], entry=tr["entry"], stop_pct=R.EXITS[ex]["stop_pct"], slip=sl))
                M = sim.metrics([x["r"] for x in T]); M["gross_mean_pct"] = round(float(np.mean([x["gross"] for x in T])) * 100, 3) if T else None
                a7 = sim.account([dict(x) for x in T], 7.0, U); a7.pop("curve"); M["acct7"] = a7["end"]
                by = {}
                for x in T: by[x["sym"]] = by.get(x["sym"], 0) + x["r"]
                tot = sum(by.values()); M["top_coin_share"] = sorted(((round(v / tot, 2) if tot > 0 else None, k) for k, v in by.items()), key=lambda z: -(z[0] or 0))[:2]
                res[f"{fam}|{th}|{ex}"] = M
                print(y, fam, th, ex, "n", M["n"], "gross", M.get("gross_mean_pct"), "net", M.get("mean_pct"), "pf", M.get("pf"), "win", M.get("win_pct"), "ci", M.get("ci95_mean_pct"), "exTop5", M.get("mean_ex_top5_pct"), "top", M.get("top_coin_share"), flush=True)
    os.makedirs(f"{ROOT}/research/experiments/EXP-019_futures_positioning/results", exist_ok=True)
    json.dump(res, open(f"{ROOT}/research/experiments/EXP-019_futures_positioning/results/{y}_{'_'.join(fams)}.json", "w"), indent=1, default=str)
