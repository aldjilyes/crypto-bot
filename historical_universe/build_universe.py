"""Build the historical Binance Spot USDT-pair registry from official public sources.
Sources: data-api.binance.vision /api/v3/exchangeInfo (current status, filters) and /api/v3/klines 1d (full trading history,
incl. BREAK/delisted pairs); data.binance.vision monthly archive (HEAD checks). Nothing is inferred beyond what the data shows."""
import urllib.parse, re
import json, urllib.request, time, datetime as dt, csv, sys, os
from concurrent.futures import ThreadPoolExecutor
API = "https://data-api.binance.vision/api/v3/"; ARC = "https://data.binance.vision/data/spot/monthly/klines/"
DAY = 86400000
def get(u, tries=4):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(u, timeout=40))
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(2 * (k + 1))
def head(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=30); return r.status == 200
    except Exception: return False
d = lambda t: dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
ym = lambda t: dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m")

ei = get(API + "exchangeInfo")
snap = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
allp = ei["symbols"]
with open("all_spot_pairs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["symbol", "base", "quote", "status", "snapshot_utc"])
    for s in allp: w.writerow([s["symbol"], s["baseAsset"], s["quoteAsset"], s["status"], snap])
usdt = [s for s in allp if s["quoteAsset"] == "USDT"]

def hist(s):
    sym = s["symbol"]; rows = []; start = 0
    while True:
        k = get(f"{API}klines?symbol={urllib.parse.quote(sym)}&interval=1d&startTime={start}&limit=1000")
        rows += k
        if len(k) < 1000: break
        start = k[-1][0] + DAY
    filt = {f["filterType"]: f for f in s["filters"]}
    out = dict(symbol=sym, base=s["baseAsset"], quote="USDT", status_now=s["status"],
               min_notional=filt.get("NOTIONAL", {}).get("minNotional", filt.get("MIN_NOTIONAL", {}).get("minNotional")),
               step_size=filt.get("LOT_SIZE", {}).get("stepSize"), tick_size=filt.get("PRICE_FILTER", {}).get("tickSize"))
    if not rows:
        out.update(first_trade_day="", last_trade_day="", trading_days=0, gaps="", flags="NO_KLINES"); return out
    t = [r[0] for r in rows]; c = [float(r[4]) for r in rows]; o = [float(r[1]) for r in rows]
    gaps = []; flags = []
    for i in range(1, len(t)):
        miss = (t[i] - t[i - 1]) // DAY - 1
        if miss >= 1:
            ratio = o[i] / c[i - 1] if c[i - 1] else 0
            gaps.append(f"{d(t[i-1]+DAY)}..{d(t[i]-DAY)}({miss}d,px_ratio={ratio:.3g})")
            if miss >= 90: flags.append("LONG_GAP_POSSIBLE_SYMBOL_REUSE")
            if ratio > 5 or (0 < ratio < 0.2): flags.append("PRICE_DISCONTINUITY_AT_GAP")
    for i in range(1, len(t)):
        if (t[i] - t[i - 1]) == DAY and c[i - 1] and (o[i] / c[i - 1] > 5 or o[i] / c[i - 1] < 0.2): flags.append("PRICE_JUMP_NO_GAP"); break
    if re.match(r"^(1000+|1M)[A-Z]", s["baseAsset"]): flags.append("UNIT_PREFIX_MULTIPLIER")
    qv = sorted(float(r[7]) for r in rows[-90:])
    last_day = d(t[-1])
    out.update(first_trade_day=d(t[0]), last_trade_day=last_day if s["status"] != "TRADING" else "",
               last_candle_day=last_day, trading_days=len(t), missing_days_inside=sum((t[i]-t[i-1])//DAY-1 for i in range(1,len(t))),
               gaps=" | ".join(gaps), median_quote_vol_last90d=round(qv[len(qv)//2]), flags=";".join(sorted(set(flags))),
               archive_first_month=ym(t[0]), archive_last_month=ym(t[-1]))
    return out

with ThreadPoolExecutor(12) as ex: R = list(ex.map(hist, usdt))
# archive spot-check: first full month and last month of 1h zip exist
def arc(r):
    if not r.get("archive_first_month"): r["archive_check"] = "n/a"; return r
    s = urllib.parse.quote(r["symbol"]); a = r["archive_first_month"]; b = r["archive_last_month"]
    ok1 = head(f"{ARC}{s}/1h/{s}-1h-{a}.zip"); ok2 = head(f"{ARC}{s}/1h/{s}-1h-{b}.zip")
    r["archive_check"] = f"first:{'OK' if ok1 else 'MISSING'};last:{'OK' if ok2 else 'MISSING'}"; return r
with ThreadPoolExecutor(16) as ex: R = list(ex.map(arc, R))
# cross-pair candidates: a BREAK pair ending within 7 days of another pair's first day (possible migration / rename)
first = {r["symbol"]: r for r in R if r.get("first_trade_day")}
for r in R:
    if r["status_now"] != "TRADING" and r.get("last_candle_day"):
        e = dt.date.fromisoformat(r["last_candle_day"])
        cands = [x["symbol"] for x in first.values() if x["symbol"] != r["symbol"]
                 and abs((dt.date.fromisoformat(x["first_trade_day"]) - e).days) <= 7
                 and (x["base"][:3] == r["base"][:3] or r["base"] in x["base"] or x["base"] in r["base"])]
        if cands: r["migration_candidates"] = ",".join(cands)
cols = ["symbol","base","quote","status_now","first_trade_day","last_trade_day","last_candle_day","trading_days","missing_days_inside","gaps",
        "flags","migration_candidates","median_quote_vol_last90d","min_notional","step_size","tick_size","archive_first_month","archive_last_month","archive_check"]
with open("usdt_pairs_history.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader()
    for r in sorted(R, key=lambda x: x["symbol"]): w.writerow(r)
json.dump(dict(snapshot_utc=snap, all_spot_pairs=len(allp), usdt_pairs=len(usdt)), open("build_meta.json", "w"), indent=1)
print("done", len(R))
