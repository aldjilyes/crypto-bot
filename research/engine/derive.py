"""Convert raw monthly 1m zips (DATA_ROOT/raw/spot/klines/1m/SYM/*.zip) into per-symbol arrays (DATA_ROOT/bars/):
  SYM_1m.npy  float32 [minutes x 4] o,h,l,c on a gap-filled minute grid (NaN where no bar), with SYM_meta.json (start minute)
  SYM_5m.npz  t(ms),o,h,l,c,qv,tbq,n  (built from 1m; bars with no 1m data are dropped)
Duplicates are dropped, rows sorted, us timestamps normalised to ms. Zips can be deleted afterwards (DELETE_ZIPS=1)."""
import glob, io, json, os, sys, zipfile, numpy as np, pandas as pd
ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "/home/claude/bd")); OUT = f"{ROOT}/bars"; os.makedirs(OUT, exist_ok=True)
COLS = ["t", "o", "h", "l", "c", "v", "ct", "qv", "n", "tbb", "tbq", "x"]
def load(sym):
    fs = sorted(glob.glob(f"{ROOT}/raw/spot/klines/1m/{sym}/*.zip")); parts = []
    for f in fs:
        z = zipfile.ZipFile(f); d = pd.read_csv(z.open(z.namelist()[0]), header=None, names=COLS, usecols=range(12))
        if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
        parts.append(d)
    d = pd.concat(parts).astype({"t": "int64"}); d["t"] = np.where(d.t > 10**14, d.t // 1000, d.t)
    d = d.drop_duplicates("t").sort_values("t"); return d, fs
def run(sym):
    if os.path.exists(f"{OUT}/{sym}_5m.npz"): return sym, "skip"
    d, fs = load(sym)
    for c in ("o", "h", "l", "c", "qv", "tbq"): d[c] = d[c].astype("float64")
    m = (d.t.values // 60000).astype(np.int64); m0 = int(m[0]); L = int(m[-1] - m0 + 1)
    A = np.full((L, 4), np.nan, np.float32); A[m - m0] = d[["o", "h", "l", "c"]].values.astype(np.float32)
    np.save(f"{OUT}/{sym}_1m.npy", A); json.dump(dict(start_minute=m0, rows=L, months=len(fs), bars=len(d)), open(f"{OUT}/{sym}_meta.json", "w"))
    g = d.assign(k=d.t // 300000).groupby("k")
    b = pd.DataFrame(dict(t=g.t.first() // 300000 * 300000, o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), qv=g.qv.sum(), tbq=g.tbq.sum(), n=g.n.sum()))
    np.savez(f"{OUT}/{sym}_5m.npz", **{k: b[k].values for k in b.columns})
    if os.environ.get("DELETE_ZIPS") == "1":
        for f in fs: os.remove(f)
    return sym, len(d)
if __name__ == "__main__":
    syms = sys.argv[1:] or sorted(os.listdir(f"{ROOT}/raw/spot/klines/1m"))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:
        for s, r in ex.map(run, syms): print(s, r, flush=True)
