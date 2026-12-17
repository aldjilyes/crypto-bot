import csv, numpy as np, pandas as pd, datetime as dt, os
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
first = {r["symbol"]: dt.date.fromisoformat(r["first_trade_day"]) for r in csv.DictReader(open("historical_universe/usdt_pairs_history.csv")) if r["first_trade_day"]}
def hist_feats(sym, hour, Y, G):
    out = np.full((len(Y), 5), np.nan, np.float32)
    df = pd.DataFrame(dict(sym=sym, hour=hour, y=Y.astype(float), g=(G >= 0.05).astype(float), i=np.arange(len(Y))))
    for s, d in df.groupby("sym", sort=False):
        d = d.sort_values("hour"); h = d.hour.values; known = h + 24          # outcome known 24h later
        cy = np.r_[0, np.cumsum(d.y.values)]; cg = np.r_[0, np.cumsum(d.g.values)]
        dayg = d.assign(day=h // 24).groupby("day").g.max(); dd = dayg.index.values; cdg = np.r_[0, np.cumsum(dayg.values)]
        for k, (W, col) in enumerate(((720, 0), (2160, 1))):
            a = np.searchsorted(known, h - W, side="right"); b = np.searchsorted(known, h, side="right"); n = b - a
            out[d.i.values, col] = np.where(n >= 48, (cy[b] - cy[a]) / np.maximum(n, 1), np.nan)
            if k == 0:
                out[d.i.values, 2] = np.where(n >= 48, (cg[b] - cg[a]) / np.maximum(n, 1), np.nan)
        a = np.searchsorted(dd, h // 24 - 30, side="left"); b = np.searchsorted(dd, h // 24 - 1, side="right")   # completed days only
        out[d.i.values, 3] = cdg[b] - cdg[a]
        f0 = first.get(s); out[d.i.values, 4] = (h // 24 - (f0 - dt.date(1970, 1, 1)).days) if f0 else np.nan
    return out
