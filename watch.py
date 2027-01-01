"""Manual-analysis watchlist (UNTESTED setups) checked on closed 15m candles. Edit watchlist.json to add/remove coins.
Opens an Issue mentioning the owner on BUY_ALERT / INVALID (once per coin). State in watch_state.json."""
import json, os, urllib.request, time
B = "https://data-api.binance.vision/api/v3/"; W = json.load(open("watchlist.json"))
st = json.load(open("watch_state.json")) if os.path.exists("watch_state.json") else {}
ev = []
for s, w in W.items():
    key = f"{s}:{w['zone'][0]}"
    if st.get(key) in ("ALERTED", "INVALID"): continue
    k = json.load(urllib.request.urlopen(f"{B}klines?symbol={s}USDT&interval=15m&limit=3", timeout=30))[:-1]
    o, l, c = float(k[-1][1]), float(k[-1][3]), float(k[-1][4])
    if c < w["invalid"]: st[key] = "INVALID"; ev.append(f"❌ {s}: الفكرة أُلغيت (إغلاق {c} تحت {w['invalid']})"); continue
    if l <= w["zone"][1] and c >= w["hold"] and c > o:
        st[key] = "ALERTED"
        ev.append(f"🟢 تنبيه شراء — تحليل يدوي غير مثبت: {s} | دخول ~{c} | وقف {w['stop']} | هدف1 {w['t1']} | هدف2 {w['t2']} | {w.get('note','')}\nضع الوقف على Binance فورًا. الضخات تنهار غالبًا (3 من 4) — مبلغ صغير.")
json.dump(st, open("watch_state.json", "w"))
if ev:
    body = "\n\n".join(ev) + "\n\n@aldjilyes"; title = f"🟢 مراقبة يدوية {time.strftime('%H:%M UTC', time.gmtime())}"; print(body)
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if os.path.exists("NOTIFY_OFF"): tok = None  # notifications paused by user 2027-01-01
    if tok: urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST", data=json.dumps({"title": title, "body": body}).encode(), headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}), timeout=20)
    tt, cid = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tt and cid:
        try: urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tt}/sendMessage", method="POST", data=json.dumps({"chat_id": cid, "text": title + "\n" + body}).encode(), headers={"Content-Type": "application/json"}), timeout=20)
        except Exception as e: print("telegram failed", e)
else: print("no events")
