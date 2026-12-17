"""Download Binance USD-M futures funding-rate history (monthly zips) for every spot USDT pair that has a perpetual.
Output: DATA_ROOT/funding/SYM.csv (calc_time_ms, interval_h, rate). Used only as an information source for spot signals."""
import csv, io, os, sys, zipfile, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "/home/claude/bd")); OUT = f"{ROOT}/funding"; os.makedirs(OUT, exist_ok=True)
A = "https://data.binance.vision/data/futures/um/monthly/fundingRate/"
months = [f"{y}-{m:02d}" for y in range(2023, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
syms = [r["symbol"] for r in csv.DictReader(open(sys.argv[1]))]
def get(u):
    try: return urllib.request.urlopen(u, timeout=60).read()
    except Exception: return None
def one(s):
    if os.path.exists(f"{OUT}/{s}.csv"): return s, "skip"
    q = urllib.parse.quote(s); rows = []
    probe = [m for m in ("2023-06", "2024-06", "2025-06", "2026-06") if get(f"{A}{q}/{q}-fundingRate-{m}.zip.CHECKSUM")]
    if not probe: return s, "none"
    for m in months:
        z = get(f"{A}{q}/{q}-fundingRate-{m}.zip")
        if not z: continue
        f = zipfile.ZipFile(io.BytesIO(z)); r = list(csv.reader(io.TextIOWrapper(f.open(f.namelist()[0]))))
        rows += [x for x in r if x and x[0].isdigit()]
    with open(f"{OUT}/{s}.csv", "w") as o:
        for x in rows: o.write(",".join(x) + "\n")
    return s, len(rows)
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, syms))
print("with funding:", sum(1 for s, r in res if isinstance(r, int) and r > 0), "none:", sum(1 for s, r in res if r == "none"))
