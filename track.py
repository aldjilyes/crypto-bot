# Tracks the user's manual trades. Open an Issue titled:  BUY PROM 4.66 4.45 5.20
#   (BUY  coin  entry  stop  target)   -> checked every 5 minutes on 1-minute candles.
# Rule: at +5% the stop moves to entry, then trails at highest price x 0.95. Closes the issue at stop/target.
import json, os, re, time, calendar, urllib.request
B = "https://data-api.binance.vision/api/v3/"
REPO, TOK = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
SF = "track_state.json"
st = json.load(open(SF)) if os.path.exists(SF) else {}

def gh(path, method="GET", data=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}", method=method,
        data=json.dumps(data).encode() if data else None,
        headers={"Authorization": f"Bearer {TOK}", "Accept": "application/vnd.github+json"})
    return json.load(urllib.request.urlopen(req, timeout=20))
def comment(n, txt): gh(f"issues/{n}/comments", "POST", {"body": txt + "\n\n@aldjilyes"})
def close(n): gh(f"issues/{n}", "PATCH", {"state": "closed"})
def f(x): return f"{x:.8g}"

issues = [i for i in gh("issues?state=open&per_page=50") if "pull_request" not in i]
now = int(time.time() * 1000)
for i in issues:
    m = re.match(r"\s*BUY\s+([A-Za-z0-9]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", i["title"], re.I)
    if not m: continue
    n = str(i["number"]); sym = m.group(1).upper().replace("USDT", "")
    entry, stop0, tp = map(float, m.group(2, 3, 4))
    s = st.get(n)
    if s is None:
        if not (stop0 < entry < tp):
            comment(i["number"], "⚠️ الصيغة: `BUY COIN الدخول الوقف الهدف` — يجب أن يكون الوقف < الدخول < الهدف."); close(i["number"]); continue
        s = st[n] = dict(sym=sym, entry=entry, stop=stop0, tp=tp, high=entry, armed=False,
                         last=calendar.timegm(time.strptime(i["created_at"], "%Y-%m-%dT%H:%M:%SZ")) * 1000)
        comment(i["number"], f"✅ بدأت المتابعة كل 5 دقائق: {sym} دخول {f(entry)} | وقف {f(stop0)} ({(stop0/entry-1)*100:.1f}%) | هدف {f(tp)} (+{(tp/entry-1)*100:.1f}%)\nعند +5% يُرفع الوقف لسعر الدخول ثم يتبع أعلى سعر × 0.95. **عدّل الوقف على Binance بنفسك عند كل تنبيه.**")
    try:
        ks = json.load(urllib.request.urlopen(f"{B}klines?symbol={sym}USDT&interval=1m&startTime={s['last']}&limit=1000", timeout=20))
    except Exception as e:
        print("price error", sym, e); continue
    done = None
    for k in ks:
        t, o, h, l = k[0], float(k[1]), float(k[2]), float(k[3])
        if t + 60000 > now: break                      # only closed candles
        if l <= s["stop"]: done = ("stop", s["stop"]); break
        if h >= s["tp"]: done = ("tp", s["tp"]); break
        if h > s["high"]:
            s["high"] = h; old = s["stop"]
            if not s["armed"] and h >= s["entry"] * 1.05:
                s["armed"] = True; s["stop"] = max(s["stop"], s["entry"])
            if s["armed"]: s["stop"] = max(s["stop"], s["high"] * 0.95)
            if s["stop"] > old * 1.005:
                comment(i["number"], f"⬆️ {sym}: أعلى سعر {f(h)} (+{(h/s['entry']-1)*100:.1f}%) → ارفع الوقف على Binance إلى **{f(s['stop'])}** ({(s['stop']/s['entry']-1)*100:+.1f}%)")
        s["last"] = t + 60000
    if done:
        r = (done[1] / s["entry"] - 1) * 100
        comment(i["number"], ("🎯 الهدف تحقق" if done[0] == "tp" else "🛑 ضُرب الوقف") + f" عند {f(done[1])} — النتيجة {r:+.1f}% (قبل الرسوم). أُغلقت المتابعة.")
        close(i["number"]); st.pop(n, None)
open_n = {str(i["number"]) for i in issues}
for n in list(st):
    if n not in open_n: st.pop(n)                      # issue closed by user
json.dump(st, open(SF, "w"), indent=1)
print("tracked", len(st))
