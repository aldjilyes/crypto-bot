import csv, re, sys, os, json, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sim, run_exp as R
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
U = sim.universe(); bases = {}
for s in U: bases.setdefault(s[:-4], s)
EV = {"E-MARGIN": r"Will Add .*Margin|Margin Will Add", "E-TAGOFF": r"Remove the (Monitoring|Seed) Tag"}
def symbols(kind, title):
    if kind == "E-TAGOFF":
        m = re.search(r"Remove the (?:Monitoring|Seed) Tag (?:for|from) (.*)", title); title = m.group(1) if m else ""
    toks = set(re.findall(r"\b([A-Z0-9]{2,12})\b", title))
    return [bases[t] for t in toks if t in bases]
sig = {k: [] for k in EV}
for r in csv.DictReader(open(f"{ROOT}/data_coverage/announcements/binance_tg.csv")):
    t = int(dt.datetime.fromisoformat(r["utc"]).timestamp() // 60)
    for k, p in EV.items():
        if re.search(p, r["title"], re.I):
            ss = symbols(k, r["title"])
            if 0 < len(ss) <= 8:
                for s in ss:
                    if R.eligible(U, s, t) and os.path.exists(f"{sim.BARS}/{s}_5m.npz"): sig[k].append((t, s))
out = {}
for k, L in sig.items():
    for ex in ("E9", "E1"):
        for y in (2024, 2025, 2026):
            if y == 2026: continue   # holdout: only after passing (separate run)
            T = []
            for t, s in L:
                if dt.datetime.fromtimestamp(t * 60, dt.timezone.utc).year != y: continue
                tr = sim.simulate_exit(s, t, **R.EXITS[ex])
                if tr: r_, sl = sim.net(tr, s); T.append(dict(sym=s, r=r_, entry_min=tr["entry_min"], exit_min=tr["exit_min"], entry=tr["entry"], stop_pct=R.EXITS[ex]["stop_pct"], slip=sl, gross=tr["exit"] / tr["entry"] - 1))
            M = sim.metrics([x["r"] for x in T]); M["gross_mean_pct"] = round(np.mean([x["gross"] for x in T]) * 100, 3) if T else None
            out[f"{k}|{ex}|{y}"] = M; print(k, ex, y, "n", M["n"], "gross", M.get("gross_mean_pct"), "net", M.get("mean_pct"), "win", M.get("win_pct"), "pf", M.get("pf"), "ci", M.get("ci95_mean_pct"))
json.dump(out, open(f"{ROOT}/research/experiments/EXP-018_binance_announcement_events/results_2024_2025.json", "w"), indent=1)
