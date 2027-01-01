# Runs all scanners once, collects events, opens a GitHub issue (and Telegram if secrets exist).
import json, subprocess, os, urllib.request, time
LABEL_TRADE = "مراقبة مهمة — يوم انهيار جماعي (لم تعد قاعدة مثبتة بعد اختبار الدقيقة، EXP-007)"
LABEL_WATCH = "مراقبة — قاعدة غير مثبتة"
NAMES = {"p7_scan.py": "P7 قوة مستقلة", "p8_scan.py": "P8 قوة +20%", "p9_scan.py": "P9 ارتداد من القاع", "wide_wake.py": "استيقاظ مبكر"}

def run(f, timeout):
    try:
        out = subprocess.run(["python3", f], capture_output=True, text=True, timeout=timeout).stdout
        return json.loads(out.strip().splitlines()[-1])
    except Exception as e:
        return {"events": [], "error": f"{f}: {e}"}


def announcement_warnings():
    """New Binance delisting / monitoring-tag notices since the last check (public Telegram preview)."""
    import html, re as _re
    st_f = "ann_state.json"; st = json.load(open(st_f)) if os.path.exists(st_f) else {"last_id": 0}
    try:
        h = urllib.request.urlopen(urllib.request.Request("https://t.me/s/binance_announcements", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e:
        print("announcements fetch failed", e); return []
    out = []; ids = _re.findall(r'data-post="binance_announcements/(\d+)"', h)
    for mid, blk in zip(ids, _re.split(r'data-post="binance_announcements/\d+"', h)[1:]):
        mid = int(mid)
        if mid <= st["last_id"]: continue
        tx = _re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', blk, _re.S)
        title = _re.sub(r"<[^>]+>", "", html.unescape(_re.sub(r"<br\s*/?>", "\n", tx.group(1)))).strip().split("\n")[0] if tx else ""
        if _re.search(r"Delist|Monitoring Tag|Seed Tag|Cease|Suspend", title, _re.I): out.append(f"⚠️ إعلان Binance: {title[:200]}")
    first = st["last_id"] == 0
    if ids: st["last_id"] = max(st["last_id"], max(int(i) for i in ids))
    json.dump(st, open(st_f, "w")); return [] if first else out

def ma50_cross():
    """Alert when BTC or ETH daily close crosses its 50-day mean (EXP-010 paper rule)."""
    f = "ma50_state.json"; st = json.load(open(f)) if os.path.exists(f) else {}; out = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        try:
            k = json.load(urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&limit=52", timeout=30))[:-1]
        except Exception as e: print("ma50 fetch failed", e); continue
        c = [float(a[4]) for a in k]; ma = sum(c[-50:]) / 50; up = c[-1] > ma; prev = st.get(sym)
        if prev is not None and prev != up:
            out.append(f"📈 {sym[:-4]} أغلق يوميًا {'فوق' if up else 'تحت'} متوسط 50 يومًا ({c[-1]:,.2f} مقابل {ma:,.2f}) — قاعدة MA50 الورقية: {'شراء/احتفاظ' if up else 'خروج إلى نقد'} (واعدة وغير معتمدة؛ الحلال قرارك)")
        st[sym] = up
    json.dump(st, open(f, "w")); return out

trade, watch, errs = [], [], []
for f, to in [("p7_scan.py", 300), ("p8_scan.py", 300), ("p9_scan.py", 600), ("wide_wake.py", 300)]:
    r = run(f, to)
    if r.get("error"): errs.append(r["error"])
    for e in r.get("events", []):
        if "REJECTED" in e: continue
        if e.startswith("CRASH_BOUNCE_COUNT"):
            if f == "p7_scan.py": trade.append(e)
            continue
        watch.append(f"[{NAMES[f]}] {e}")

watch = ma50_cross() + announcement_warnings() + watch
if os.environ.get("TEST_NOTIFY") == "1": watch.append("🔔 اختبار إشعار — تجاهل هذه الرسالة")
if not (trade or watch):
    print("no events", errs); raise SystemExit
lines = []
if trade: lines += [f"## {LABEL_TRADE}"] + [f"- {x}" for x in trade]
if watch: lines += [f"## {LABEL_WATCH}"] + [f"- {x}" for x in watch]
lines += ["", "الأوامر يدخلها المستخدم بنفسه. ضع وقفًا حقيقيًا على Binance.", "@aldjilyes"]
body = "\n".join(lines)
title = ("⚠️ يوم انهيار: " if trade else "👀 مراقبة: ") + time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
print(title); print(body)

tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
if os.path.exists("NOTIFY_OFF"): tok = None  # notifications paused by user 2027-01-01; logs still printed
if tok and repo:
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST",
        data=json.dumps({"title": title, "body": body}).encode(),
        headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
    urllib.request.urlopen(req, timeout=20)
tt, cid = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if tt and cid:
    req = urllib.request.Request(f"https://api.telegram.org/bot{tt}/sendMessage", method="POST",
        data=json.dumps({"chat_id": cid, "text": title + "\n" + body}).encode(),
        headers={"Content-Type": "application/json"})
    try: urllib.request.urlopen(req, timeout=20)
    except Exception as e: print("telegram failed", e)
