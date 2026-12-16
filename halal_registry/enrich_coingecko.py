"""Collect descriptive facts for every base asset of Binance USDT pairs from CoinGecko's public API.
Mapping Binance pair -> CoinGecko id comes from CoinGecko's own Binance ticker list (no guessing by ticker).
Output: halal_registry/coingecko_raw.json (resumable cache). No compliance decisions are made here."""
import json, os, time, urllib.request, csv
CG = "https://api.coingecko.com/api/v3/"; OUT = "halal_registry/coingecko_raw.json"
def get(u):
    for k in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research"}), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(30 if e.code == 429 else 5 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    return None
cache = json.load(open(OUT)) if os.path.exists(OUT) else {"map": {}, "coins": {}}
if not cache["map"]:
    page = 1
    while True:
        r = get(f"{CG}exchanges/binance/tickers?page={page}&depth=false")
        if not r or not r.get("tickers"): break
        for t in r["tickers"]:
            if t.get("target") == "USDT": cache["map"][t["base"]] = t.get("coin_id")
        page += 1; time.sleep(2.5)
    json.dump(cache, open(OUT, "w"))
bases = sorted({r["base"] for r in csv.DictReader(open("historical_universe/usdt_pairs_history.csv"))})
t0 = time.time()
for b in bases:
    cid = cache["map"].get(b)
    if not cid or cid in cache["coins"]: continue
    if time.time() - t0 > 5.3 * 3600: break                       # stay inside the 6h Actions limit; rerun resumes
    c = get(f"{CG}coins/{cid}?localization=false&tickers=false&market_data=false&community_data=false&developer_data=false&sparkline=false")
    if c:
        cache["coins"][cid] = dict(name=c.get("name"), symbol=c.get("symbol"), categories=c.get("categories"),
            description=(c.get("description") or {}).get("en", "")[:1500], homepage=((c.get("links") or {}).get("homepage") or [""])[0],
            genesis_date=c.get("genesis_date"), asset_platform=c.get("asset_platform_id"), fetched_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        json.dump(cache, open(OUT, "w"))
    time.sleep(2.5)
print("mapped", sum(1 for b in bases if cache["map"].get(b)), "of", len(bases), "| coins fetched", len(cache["coins"]))
