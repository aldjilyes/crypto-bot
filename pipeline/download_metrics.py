"""Download Binance USD-M futures 5-minute 'metrics' (open interest, top-trader and global long/short ratios, taker long/short
volume ratio) daily archives for a symbol list and a date range; write one gzip CSV per symbol-year to OUT_DIR.
Usage: python3 pipeline/download_metrics.py symbols.txt 2023-01-01 2023-12-31 OUT_DIR [shard i/N]"""
import csv, datetime as dt, gzip, io, os, sys, zipfile, zlib, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
A = "https://data.binance.vision/data/futures/um/daily/metrics/"
syms = [x.strip() for x in open(sys.argv[1]) if x.strip()]; d0 = dt.date.fromisoformat(sys.argv[2]); d1 = dt.date.fromisoformat(sys.argv[3]); OUT = sys.argv[4]
if len(sys.argv) > 5: i, n = map(int, sys.argv[5].split("/")); syms = [s for s in syms if zlib.crc32(s.encode()) % n == i]
os.makedirs(OUT, exist_ok=True); days = [d0 + dt.timedelta(k) for k in range((d1 - d0).days + 1)]
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3 * (k + 1))
        except Exception: time.sleep(3 * (k + 1))
    return None
def one(s):
    f = f"{OUT}/{s}_{d0.year}.csv.gz"
    if os.path.exists(f): return s, "skip"
    def day(d):
        z = get(f"{A}{s}/{s}-metrics-{d.isoformat()}.zip")
        if not z: return []
        zz = zipfile.ZipFile(io.BytesIO(z)); r = list(csv.reader(io.TextIOWrapper(zz.open(zz.namelist()[0]))))
        return [x for x in r[1:] if x]
    with ThreadPoolExecutor(8) as ex: parts = list(ex.map(day, days))
    rows = [x for p in parts for x in p]
    with gzip.open(f, "wt") as o:
        o.write("create_time,symbol,oi,oi_value,top_acct_ls,top_pos_ls,global_ls,taker_ls\n")
        for x in rows: o.write(",".join(x[:8]) + "\n")
    return s, len(rows)
for s in syms: print(one(s), flush=True)
