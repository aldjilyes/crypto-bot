"""Record live best bid/ask for all TRADING USDT pairs (forward spread dataset for the cost model)."""
import json, os, time, urllib.request, gzip
B = "https://data-api.binance.vision/api/v3/"
bt = json.load(urllib.request.urlopen(B + "ticker/bookTicker", timeout=40))
ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); os.makedirs("data_coverage/spreads", exist_ok=True)
f = f"data_coverage/spreads/{time.strftime('%Y-%m-%d', time.gmtime())}.csv"; new = not os.path.exists(f)
with open(f, "a") as o:
    if new: o.write("utc,symbol,bid,ask,bid_qty,ask_qty,spread_pct\n")
    for x in bt:
        s = x["symbol"]
        if not s.endswith("USDT"): continue
        b, a = float(x["bidPrice"]), float(x["askPrice"])
        if b > 0 and a > 0: o.write(f"{ts},{s},{b},{a},{x['bidQty']},{x['askQty']},{(a-b)/((a+b)/2)*100:.4f}\n")
print("rows written", f)
