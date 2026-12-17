"""Collect Binance announcement titles + timestamps from the public Telegram web preview t.me/s/binance_announcements.
Pages backwards until messages are older than STOP (default 2024-01-01). Output: data_coverage/announcements/binance_tg.csv
Fields: msg_id, utc, title (first line of the post). Facts only; event classification is done separately."""
import csv, html, os, re, sys, time, urllib.request
STOP = sys.argv[1] if len(sys.argv) > 1 else "2024-01-01"
OUT = "data_coverage/announcements/binance_tg.csv"; os.makedirs(os.path.dirname(OUT), exist_ok=True)
seen = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)): seen[int(r["msg_id"])] = r
def page(before=None):
    u = "https://t.me/s/binance_announcements" + (f"?before={before}" if before else "")
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "ignore")
        except Exception as e: time.sleep(5 * (k + 1))
    return ""
before = min(seen) if seen else None; oldest = "9999"; n0 = len(seen); t0 = time.time()
while oldest >= STOP and time.time() - t0 < 5 * 3600:
    h = page(before)
    blocks = re.findall(r'data-post="binance_announcements/(\d+)".*?(?=data-post="binance_announcements/|\Z)', h, re.S)
    ids = re.findall(r'data-post="binance_announcements/(\d+)"', h)
    if not ids: break
    for mid, blk in zip(ids, re.split(r'data-post="binance_announcements/\d+"', h)[1:]):
        dt = re.search(r'<time datetime="([^"]+)"', blk); tx = re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', blk, re.S)
        if not dt: continue
        title = html.unescape(re.sub(r"<br\s*/?>", "\n", tx.group(1))) if tx else ""
        title = re.sub(r"<[^>]+>", "", title).strip().split("\n")[0][:300]
        seen[int(mid)] = dict(msg_id=int(mid), utc=dt.group(1), title=title)
    before = min(int(i) for i in ids); oldest = min(seen[int(i)]["utc"] for i in ids if int(i) in seen)[:10]
    time.sleep(1.5)
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, ["msg_id", "utc", "title"]); w.writeheader()
    for k in sorted(seen): w.writerow(seen[k])
print("messages", len(seen), "new", len(seen) - n0, "oldest", oldest)
