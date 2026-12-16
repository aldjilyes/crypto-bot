"""Validate downloaded monthly kline zips: timestamp normalization (Binance spot archives switched to microseconds
from 2025-01-01), duplicates, gaps, non-monotonic rows, OHLC sanity. Writes data_coverage/integrity_<interval>.csv."""
import csv, glob, io, os, sys, zipfile
ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "~/binance_data"))
STEP = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000}
iv = sys.argv[1] if len(sys.argv) > 1 else "1m"
out = []
for p in sorted(glob.glob(f"{ROOT}/raw/spot/klines/{iv}/*/*.zip")):
    sym = p.split("/")[-2]; mo = p[-11:-4]
    rows = list(csv.reader(io.TextIOWrapper(zipfile.ZipFile(p).open(zipfile.ZipFile(p).namelist()[0]))))
    if rows and not rows[0][0].isdigit(): rows = rows[1:]                       # header in some files
    ts = [int(r[0]) for r in rows]; ts = [t // 1000 if t > 10**14 else t for t in ts]   # us -> ms
    d = [b - a for a, b in zip(ts, ts[1:])]
    dup = sum(1 for x in d if x == 0); back = sum(1 for x in d if x < 0)
    gaps = sum(x // STEP[iv] - 1 for x in d if x > STEP[iv])
    bad = sum(1 for r in rows if not (float(r[3]) <= min(float(r[1]), float(r[4])) <= max(float(r[1]), float(r[4])) <= float(r[2])))
    zero_vol = sum(1 for r in rows if float(r[5]) == 0)
    q = "OK" if not (dup or back or bad) else "ERROR"
    if q == "OK" and gaps: q = "GAPS"
    out.append(dict(symbol=sym, interval=iv, month=mo, rows=len(rows), first_ms=ts[0] if ts else "", last_ms=ts[-1] if ts else "",
                    missing_bars=gaps, duplicates=dup, non_monotonic=back, bad_ohlc=bad, zero_volume_bars=zero_vol, status=q))
os.makedirs("data_coverage", exist_ok=True)
with open(f"data_coverage/integrity_{iv}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0].keys()) if out else ["symbol"]); w.writeheader(); w.writerows(out)
print(f"{len(out)} files | " + ", ".join(f"{k}:{sum(1 for o in out if o['status']==k)}" for k in ("OK", "GAPS", "ERROR")))
