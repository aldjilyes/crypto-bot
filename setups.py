"""Paper-track every manual setup as if real (1m candles, no look-ahead). Runs every 5 min in track.yml. No notifications.
limit: fills when a 1m low <= zone_hi (and, if confirm_close_above, after a 15m close above it); fill price = min(entry, open of fill minute).
breakout: fills at the open of the minute after a 15m close > level. Unfilled after 24h -> EXPIRED.
After fill: stop first, then target (high > target). At +5% from fill, stop -> fill price (user rule: whole position). Fee 0.1%/side."""
import json, os, time, calendar, urllib.request
B = "https://data-api.binance.vision/api/v3/klines"; F = 0.001
P = lambda s: calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")) * 1000
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t / 1000))
def kl(sym, iv, start):
    out = []
    while True:
        r = json.load(urllib.request.urlopen(f"{B}?symbol={sym}&interval={iv}&startTime={start}&limit=1000", timeout=30))
        out += [dict(t=x[0], o=float(x[1]), h=float(x[2]), l=float(x[3]), c=float(x[4]), T=x[6]) for x in r if x[6] < time.time() * 1000]
        if len(r) < 1000: return out
        start = r[-1][0] + 1
S = json.load(open("setups.json")); st = json.load(open("setups_state.json")) if os.path.exists("setups_state.json") else {}
for s in S:
    z = st.get(s["id"], {"status": "PENDING"})
    if z["status"] in ("TARGET", "STOP", "BREAKEVEN", "EXPIRED"): st[s["id"]] = z; continue
    z.pop("exit", None); z.pop("exit_t", None); z.pop("net_pct", None)
    t0 = P(s["created"])
    try: m1 = kl(s["sym"], "1m", t0); m15 = kl(s["sym"], "15m", t0)
    except Exception as e: print(s["id"], "fetch", e); continue
    if z["status"] == "PENDING" and s.get("filled_at"):
        z = {"status": "OPEN", "fill_t": s["filled_at"], "fill": s["entry"], "stop": s["stop"], "be": False}
    if z["status"] == "PENDING":
        arm = None
        if s["type"] == "breakout" or s.get("confirm_close_above"):
            lv = s.get("level") or s["confirm_close_above"]; arm = next((c["T"] + 1 for c in m15 if c["c"] > lv), None)
        fill = None
        for c in m1:
            if c["t"] > t0 + 86400000: break
            if s["type"] == "breakout":
                if arm and c["t"] >= arm: fill = (c["t"], c["o"]); break
            elif (arm is None and not s.get("confirm_close_above")) or (arm and c["t"] >= arm):
                if c["l"] <= s["zone_hi"]: fill = (c["t"], min(s["entry"], c["o"])); break
        if fill: z = {"status": "OPEN", "fill_t": iso(fill[0]), "fill": fill[1], "stop": s["stop"], "be": False}
        elif m1 and m1[-1]["t"] > t0 + 86400000: z = {"status": "EXPIRED"}
    if z["status"] == "OPEN":
        ft = P(z["fill_t"]); e = z["fill"]; z["stop"] = s["stop"]; z["be"] = False   # replay from fill with original stop (no look-ahead)
        for c in m1:
            if c["t"] < ft: continue
            if c["l"] <= z["stop"]:
                px = min(z["stop"], c["o"]); z.update(status="BREAKEVEN" if z["be"] else "STOP", exit=px, exit_t=iso(c["t"])); break
            if c["h"] > s["target"]: z.update(status="TARGET", exit=s["target"], exit_t=iso(c["t"])); break
            if not z["be"] and c["h"] >= e * 1.05: z["be"] = True; z["stop"] = max(z["stop"], e)
        if "exit" in z: z["net_pct"] = round((z["exit"] / e * (1 - F) ** 2 - 1) * 100, 2)
        else: z["last"] = m1[-1]["c"] if m1 else None
    st[s["id"]] = z; print(s["id"], z)
json.dump(st, open("setups_state.json", "w"), indent=1, ensure_ascii=False)
