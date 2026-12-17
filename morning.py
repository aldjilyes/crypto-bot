"""Daily market-state report (opens an Issue mentioning the owner). Facts only; no trade advice."""
import json, os, urllib.request, time
B = "https://data-api.binance.vision/api/v3/"; g = lambda u: json.load(urllib.request.urlopen(u, timeout=40))
k = g(B + "klines?symbol=BTCUSDT&interval=1d&limit=31"); c = [float(x[4]) for x in k]
ma30 = sum(c[-31:-1]) / 30; r1 = c[-1]/c[-2]-1; r3 = c[-1]/c[-4]-1; r7 = c[-1]/c[-8]-1
regime = "صاعد (BTC فوق متوسط 30 يومًا)" if c[-1] > ma30 else "هابط (BTC تحت متوسط 30 يومًا)"
T = [x for x in g(B + "ticker/24hr") if x["symbol"].endswith("USDT") and float(x["quoteVolume"]) > 2e6
     and not any(x["symbol"].startswith(s) for s in ("USDC", "FDUSD", "TUSD", "USDP", "EUR", "AEUR", "USD1", "XUSD", "BFUSD"))]
up = sum(float(x["priceChangePercent"]) > 0 for x in T); s = sorted(T, key=lambda x: float(x["priceChangePercent"]))
p = {}
for f, n in (("p7_state.json", "P7"), ("p8_state.json", "P8"), ("p9_state.json", "P9")):
    try: st = json.load(open(f)); p[n] = f"{st['balance']:.2f} USDT، صفقات {st.get('completed',0)}، مفتوحة: {(st.get('open') or {}).get('s','لا')}"
    except Exception: pass
def ma50_lines():
    out = []
    for s in ("BTCUSDT", "ETHUSDT"):
        k = g(B + f"klines?symbol={s}&interval=1d&limit=52"); cc = [float(x[4]) for x in k][:-1]   # closed days only
        ma = sum(cc[-50:]) / 50; up = cc[-1] > ma
        out.append(f"- {s[:-4]}: إغلاق {cc[-1]:,.2f} | MA50 {ma:,.2f} ({(cc[-1]/ma-1)*100:+.1f}%) → {'شراء/احتفاظ (فوق المتوسط)' if up else 'نقد (تحت المتوسط)'}")
    return out
lines = [f"## حالة السوق — {time.strftime('%Y-%m-%d', time.gmtime())}",
 f"- BTC: {c[-1]:,.0f} | 24س {r1*100:+.1f}% | 3 أيام {r3*100:+.1f}% | 7 أيام {r7*100:+.1f}% | عن متوسط 30 يومًا {(c[-1]/ma30-1)*100:+.1f}%",
 f"- الحالة: **{regime}** — لا توجد حاليًا أي قاعدة معتمدة؛ كل الإشارات مراقبة فقط.",
 f"- العملات السائلة (>2M$): {len(T)} — صاعدة {up} / هابطة {len(T)-up}",
 "- الأعلى: " + ", ".join(f"{x['symbol'][:-4]} {float(x['priceChangePercent']):+.0f}%" for x in s[-5:][::-1]),
 "- الأدنى: " + ", ".join(f"{x['symbol'][:-4]} {float(x['priceChangePercent']):+.0f}%" for x in s[:5]),
 "### قاعدة MA50 للمتابعة الورقية (EXP-010، واعدة وغير معتمدة)"] + ma50_lines() + ["", "### المحافظ الورقية (قواعد غير مثبتة)"] + [f"- {n}: {v}" for n, v in p.items()] + [
 "", "تذكير: الحلال يُتحقق منه قبل الشراء. لا توجد أوامر تلقائية.", "@aldjilyes"]
body = "\n".join(lines); title = f"☀️ تقرير الصباح {time.strftime('%Y-%m-%d', time.gmtime())}"; print(body)
tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
if tok:
    urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST",
        data=json.dumps({"title": title, "body": body}).encode(), headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}), timeout=20)
tt, cid = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if tt and cid:
    try: urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tt}/sendMessage", method="POST",
            data=json.dumps({"chat_id": cid, "text": title + "\n" + body}).encode(), headers={"Content-Type": "application/json"}), timeout=20)
    except Exception as e: print("telegram failed", e)
