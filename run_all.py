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
