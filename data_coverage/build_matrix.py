"""Data coverage matrix per USDT pair: trading period (from daily klines), archive availability per interval
(HEAD on first and last archived month), missing periods, local holdings, quality status."""
import csv, os, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
ARC = "https://data.binance.vision/data/spot/monthly/klines/"; IVS = ["1m", "5m", "15m", "1h"]
U = list(csv.DictReader(open("historical_universe/usdt_pairs_history.csv")))
LOCAL_1H = "/home/claude/research/data"   # sandbox-only hourly cache from earlier work (2024+), informational
def head(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=30).status == 200
    except Exception: return False
def row(r):
    s = r["symbol"]; q = urllib.parse.quote(s); a, b = r["archive_first_month"], r["archive_last_month"]
    o = dict(symbol=s, base=r["base"], status_now=r["status_now"], listing_first_trade_day=r["first_trade_day"],
             delisting_last_trade_day=r["last_trade_day"], trading_days=r["trading_days"])
    for iv in IVS:
        f1 = head(f"{ARC}{q}/{iv}/{q}-{iv}-{a}.zip"); f2 = head(f"{ARC}{q}/{iv}/{q}-{iv}-{b}.zip")
        o[f"archive_{iv}"] = f"{a}..{b}" if f1 and f2 else (f"{a}..(last month not yet archived)" if f1 else "NOT_FOUND")
    o["missing_periods"] = r["gaps"]
    o["local_1h_cache"] = "yes(2024+)" if os.path.exists(f"{LOCAL_1H}/{r['base']}.csv") else "no"
    fl = r["flags"]; st = "OK"
    if r["missing_days_inside"] not in ("", "0"): st = "GAPS"
    if "REUSE" in fl or "DISCONTINUITY" in fl or "JUMP" in fl: st = "REVIEW_CONTINUITY"
    if all(o[f"archive_{iv}"] == "NOT_FOUND" for iv in IVS): st = "NOT_ARCHIVED_YET" if r["status_now"] == "TRADING" else "NOT_ARCHIVED"
    o["quality_status"] = st; o["flags"] = fl
    return o
with ThreadPoolExecutor(16) as ex: R = list(ex.map(row, U))
with open("data_coverage/coverage_matrix.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(R[0].keys())); w.writeheader(); w.writerows(sorted(R, key=lambda x: x["symbol"]))
from collections import Counter
print(Counter(x["quality_status"] for x in R)); print({iv: sum(1 for x in R if x[f"archive_{iv}"] != "NOT_FOUND") for iv in IVS})
