"""Resumable, checksum-verified downloader for data.binance.vision spot monthly klines.
Raw data is written OUTSIDE the git repo (DATA_ROOT, default ~/binance_data). One task = (symbol, interval, month).
State: DATA_ROOT/manifest.jsonl (append-only; last record per task wins). Already-verified files are never re-downloaded.
Usage: python3 pipeline/download.py --intervals 1m --start 2023-01 --end 2026-11 [--symbols A,B] [--shard 0/8] [--max-minutes 330]"""
import argparse, csv, hashlib, json, os, time, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
ARC = "https://data.binance.vision/data/spot/monthly/klines/"
ap = argparse.ArgumentParser()
ap.add_argument("--intervals", default="1m"); ap.add_argument("--start", default="2023-01"); ap.add_argument("--end", default="2026-11")
ap.add_argument("--symbols", default=""); ap.add_argument("--universe", default="historical_universe/usdt_pairs_history.csv")
ap.add_argument("--shard", default="0/1"); ap.add_argument("--max-minutes", type=float, default=330); ap.add_argument("--workers", type=int, default=6)
ap.add_argument("--trust-manifest", action="store_true", help="skip tasks marked OK even if the file is not on this disk (already packed into a release)")
a = ap.parse_args()
ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "~/binance_data")); MAN = os.environ.get("MANIFEST", f"{ROOT}/manifest.jsonl")
os.makedirs(ROOT, exist_ok=True)
def months(a, b):
    y, m = map(int, a.split("-")); Y, M = map(int, b.split("-"))
    while (y, m) <= (Y, M): yield f"{y:04d}-{m:02d}"; m += 1; y, m = (y + 1, 1) if m > 12 else (y, m)
U = list(csv.DictReader(open(a.universe)))
want = set(a.symbols.split(",")) if a.symbols else None
tasks = []
for r in U:
    s = r["symbol"]
    if want and s not in want: continue
    if not r["archive_first_month"]: continue
    lo = max(a.start, r["archive_first_month"]); hi = min(a.end, r["archive_last_month"] or a.end)
    for iv in a.intervals.split(","):
        for mo in months(lo, hi): tasks.append((s, iv, mo))
import zlib
i, n = map(int, a.shard.split("/")); tasks = [t for t in sorted(tasks) if zlib.crc32(t[0].encode()) % n == i]   # stable per symbol
done = {}
if os.path.exists(MAN):
    for line in open(MAN):
        x = json.loads(line); done[(x["symbol"], x["interval"], x["month"])] = x["status"]
pth = lambda t: f"{ROOT}/raw/spot/klines/{t[1]}/{t[0]}/{t[0]}-{t[1]}-{t[2]}.zip"
todo = [t for t in tasks if done.get(t) != "NOT_IN_ARCHIVE" and not (done.get(t) == "OK" and (a.trust_manifest or os.path.exists(pth(t))))]
print(f"tasks {len(tasks)} | already done {len(tasks)-len(todo)} | to do {len(todo)}", flush=True)
def fetch(u):
    for k in range(5):
        try: return urllib.request.urlopen(u, timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(5 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    raise RuntimeError("retries exhausted")
t0 = time.time()
def job(t):
    s, iv, mo = t
    if (time.time() - t0) / 60 > a.max_minutes: return None
    q = urllib.parse.quote(s); name = f"{s}-{iv}-{mo}.zip"; url = f"{ARC}{q}/{iv}/{urllib.parse.quote(name)}"
    path = f"{ROOT}/raw/spot/klines/{iv}/{s}/{name}"
    try:
        ck = fetch(url + ".CHECKSUM")
        if ck is None: return dict(symbol=s, interval=iv, month=mo, status="NOT_IN_ARCHIVE")
        exp = ck.decode().split()[0]
        if not (os.path.exists(path) and hashlib.sha256(open(path, "rb").read()).hexdigest() == exp):
            data = fetch(url)
            if data is None: return dict(symbol=s, interval=iv, month=mo, status="NOT_IN_ARCHIVE")
            got = hashlib.sha256(data).hexdigest()
            if got != exp: return dict(symbol=s, interval=iv, month=mo, status="CHECKSUM_FAIL")
            os.makedirs(os.path.dirname(path), exist_ok=True); open(path + ".part", "wb").write(data); os.replace(path + ".part", path)
        return dict(symbol=s, interval=iv, month=mo, status="OK", sha256=exp, bytes=os.path.getsize(path))
    except Exception as e:
        return dict(symbol=s, interval=iv, month=mo, status="ERROR", error=str(e)[:200])
with open(MAN, "a") as f, ThreadPoolExecutor(a.workers) as ex:
    for r in ex.map(job, todo):
        if r is None: continue
        r["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); f.write(json.dumps(r) + "\n"); f.flush()
print("finished; rerun to resume anything not OK", flush=True)
