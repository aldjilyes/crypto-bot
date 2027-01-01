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

def ta_lines():
    """Daily classic technical scan (untested, manual analysis aid): daily trend, RSI, key levels."""
    import re as _re
    def ema(a, n):
        k = 2 / (n + 1); e = a[0]
        for x in a[1:]: e = x * k + e * (1 - k)
        return e
    def rsi(c, n=14):
        u = d = 0.0
        for i in range(1, n + 1): ch = c[i] - c[i - 1]; u += max(ch, 0); d += max(-ch, 0)
        u /= n; d /= n
        for i in range(n + 1, len(c)): ch = c[i] - c[i - 1]; u = (u * (n - 1) + max(ch, 0)) / n; d = (d * (n - 1) + max(-ch, 0)) / n
        return 100 - 100 / (1 + u / (d + 1e-12))
    ex = _re.compile(r"^(USDC|FDUSD|TUSD|USDP|EUR|AEUR|USD1|XUSD|BFUSD|PAXG|WBTC|WBETH|BNSOL|U)USDT$|(UP|DOWN|BULL|BEAR)USDT$|[A-Z]{2,}BUSDT$")
    excl = set("GLMR MOVR RARE ICX SOPH HIFI BSW BAKE MBOX AT GNS HEI".split())
    tk = sorted([x for x in T if not ex.search(x["symbol"]) and "USD" not in x["symbol"][:-4] and x["symbol"][:-4] not in excl and float(x["quoteVolume"]) > 1e6], key=lambda x: -float(x["quoteVolume"]))[:160]
    up, oversold, active = [], [], []
    for x in tk:
        s = x["symbol"]
        try: k = g(B + f"klines?symbol={s}&interval=1d&limit=90")[:-1]
        except Exception: continue
        if len(k) < 60: continue
        c = [float(a[4]) for a in k]; h = [float(a[2]) for a in k]; l = [float(a[3]) for a in k]
        e20, e50, r = ema(c, 20), ema(c, 50), rsi(c); hi30 = max(h[-30:]); lo3 = min(l[-3:]); last = c[-1]
        o = [float(a[1]) for a in k]; big = sum(1 for i in range(len(k) - 30, len(k)) if h[i] / o[i] - 1 >= 0.20)
        if big >= 3: active.append((-big, f"- {s[:-4]}: {big} أيام بصعود +20% خلال 30 يومًا | السعر {last:.5g} | RSI {r:.0f} | {'فوق' if last > e20 else 'تحت'} EMA20 ({e20:.5g}) | دعم 3 أيام {lo3:.5g} | قمة 30 يومًا {hi30:.5g}"))
        if last > e20 > e50:
            entry = max(e20, lo3 * 1.01); stop = min(e20, lo3) * 0.97
            up.append((r, f"- {s[:-4]}: {last:.5g} | RSI {r:.0f} | دخول عند التصحيح {entry:.5g} | وقف {stop:.5g} | هدف {hi30:.5g} (قمة 30 يومًا)"))
        elif r < 30 and c[-1] > c[-2]:
            oversold.append((r, f"- {s[:-4]}: {last:.5g} | RSI {r:.0f} (تشبّع بيعي + يوم أخضر) | وقف تحت {min(l[-3:]):.5g} | هدف أول EMA20 {e20:.5g}"))
    out = ["### التحليل الفني اليومي — للمراقبة فقط (اختُبرت هذه القواعد على 2023-2026 وخسرت كل سنة، EXP-020)"]
    out += ["**اتجاه صاعد (السعر > EMA20 > EMA50):**"] + ([u[1] for u in sorted(up)[:8]] or ["- لا توجد"])
    out += ["**العملات النشيطة (+20% في يوم واحد 3 مرات أو أكثر خلال 30 يومًا) — أكثر عرضة لحركات كبيرة في الاتجاهين:**"] + ([a[1] for a in sorted(active)[:12]] or ["- لا توجد"])
    out += ["**تصحيح/تشبّع بيعي (دخول سريع وخروج سريع):**"] + ([o[1] for o in sorted(oversold)[:6]] or ["- لا توجد"])
    return out

lines = [f"## حالة السوق — {time.strftime('%Y-%m-%d', time.gmtime())}",
 f"- BTC: {c[-1]:,.0f} | 24س {r1*100:+.1f}% | 3 أيام {r3*100:+.1f}% | 7 أيام {r7*100:+.1f}% | عن متوسط 30 يومًا {(c[-1]/ma30-1)*100:+.1f}%",
 f"- الحالة: **{regime}** — لا توجد حاليًا أي قاعدة معتمدة؛ كل الإشارات مراقبة فقط.",
 f"- العملات السائلة (>2M$): {len(T)} — صاعدة {up} / هابطة {len(T)-up}",
 "- الأعلى: " + ", ".join(f"{x['symbol'][:-4]} {float(x['priceChangePercent']):+.0f}%" for x in s[-5:][::-1]),
 "- الأدنى: " + ", ".join(f"{x['symbol'][:-4]} {float(x['priceChangePercent']):+.0f}%" for x in s[:5]),
 "### قاعدة MA50 للمتابعة الورقية (EXP-010، واعدة وغير معتمدة)"] + ma50_lines() + [""] + ta_lines() + ["", "### المحافظ الورقية (قواعد غير مثبتة)"] + [f"- {n}: {v}" for n, v in p.items()] + [
 "", "تذكير: الحلال يُتحقق منه قبل الشراء. لا توجد أوامر تلقائية.", "@aldjilyes"]
body = "\n".join(lines); title = f"☀️ تقرير الصباح {time.strftime('%Y-%m-%d', time.gmtime())}"; print(body)
tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
if os.path.exists("NOTIFY_OFF"): tok = None  # notifications paused by user 2027-01-01; logs still printed
if tok:
    urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST",
        data=json.dumps({"title": title, "body": body}).encode(), headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}), timeout=20)
tt, cid = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if tt and cid:
    try: urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tt}/sendMessage", method="POST",
            data=json.dumps({"chat_id": cid, "text": title + "\n" + body}).encode(), headers={"Content-Type": "application/json"}), timeout=20)
    except Exception as e: print("telegram failed", e)
