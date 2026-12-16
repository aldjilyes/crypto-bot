"""Build the DRAFT coin-level Sharia review registry. Every coin starts as PENDING_REVIEW.
This script states facts and lists review topics; it makes NO compliance decision. Only the user changes status."""
import csv, json, re, os, time
U = list(csv.DictReader(open("historical_universe/usdt_pairs_history.csv")))
cg = json.load(open("halal_registry/coingecko_raw.json")) if os.path.exists("halal_registry/coingecko_raw.json") else {"map": {}, "coins": {}}
OLD = "halal_registry/registry.csv"   # user decisions are preserved across rebuilds
prev = {r["symbol"]: r for r in csv.DictReader(open(OLD))} if os.path.exists(OLD) else {}
TOPICS = [  # (pattern on CoinGecko categories, review topic text)
    (r"stablecoin", "Stablecoin: check reserve assets and whether reserves earn interest"),
    (r"lending|borrowing|money market|cdp", "Lending/borrowing protocol: check for interest (riba)"),
    (r"yield|liquid staking|restaking|staking pool", "Yield / staking product: check source of returns"),
    (r"gambl|casino|betting|prediction market|lottery", "Gambling / prediction markets: check for maysir"),
    (r"derivative|perpetual|options|leverage", "Derivatives / leverage activity"),
    (r"tokenized stock|tokenized (asset|equit)|real world asset|rwa", "Tokenized / real-world assets: check underlying asset"),
    (r"meme", "Meme coin: no stated underlying utility"),
    (r"fan token", "Fan token: check underlying club activities"),
    (r"exchange-based|cex token|centralized exchange", "Exchange token: check exchange's business lines (incl. margin/interest)"),
    (r"insurance", "Insurance protocol: check for gharar"),
    (r"adult|nsfw", "Adult content"),
    (r"alcohol|tobacco|cannabis", "Prohibited goods"),
]
EXCL_PRIOR = set("CAKE ETHFI SKY PENDLE CRV MKR LDO WBETH JST QI FXS LISTA PREDICT WLFI".split())
MONITOR = set("GLMR MOVR RARE ICX SOPH HIFI BSW BAKE MBOX AT GNS HEI".split())
by_base = {}
for r in U: by_base.setdefault(r["base"], []).append(r)
rows = []
for b, prs in sorted(by_base.items()):
    cid = cg["map"].get(b); c = cg["coins"].get(cid) if cid else None
    cats = (c or {}).get("categories") or []
    topics = [t for p, t in TOPICS if any(re.search(p, x or "", re.I) for x in cats)]
    if re.search(r"(UP|DOWN|BULL|BEAR)$", b) and len(b) > 4: topics.append("Leveraged token (Binance leveraged product)")
    if re.match(r".+B$", b) and "tokenized" not in " ".join(topics).lower() and any("stock" in (x or "").lower() for x in cats): topics.append("Possible tokenized stock")
    notes = []
    if b in EXCL_PRIOR: notes.append("Excluded in earlier working lists (not a ruling)")
    if b in MONITOR: notes.append("Binance monitoring/delisting tag noted Dec 2026")
    if not c: notes.append("No CoinGecko record mapped from Binance tickers; facts must be collected manually")
    desc = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (c or {}).get("description") or "")).strip()
    purpose = " ".join(re.split(r"(?<=[.!?])\s", desc)[:2])[:400]
    p = prev.get(b, {})
    rows.append(dict(symbol=b, project_name=(c or {}).get("name", ""), coingecko_id=cid or "",
        project_category="; ".join(x for x in cats if x)[:300], economic_purpose_per_source=purpose,
        activity_info=f"homepage={(c or {}).get('homepage','')}; platform={(c or {}).get('asset_platform') or 'own chain/unknown'}; genesis={(c or {}).get('genesis_date') or 'n/a'}",
        sources=(f"https://www.coingecko.com/en/coins/{cid} (fetched {(c or {}).get('fetched_utc','')})" if c else "") + "; Binance exchangeInfo/klines",
        binance_usdt_pairs="; ".join(f"{x['symbol']}:{x['status_now']}:{x['first_trade_day']}..{x['last_trade_day'] or 'now'}" for x in prs),
        review_topics=" | ".join(topics), proposed_review_notes=" | ".join(notes),
        review_date=p.get("review_date", ""), reviewer=p.get("reviewer", ""), review_source=p.get("review_source", ""),
        status=p.get("status", "PENDING_REVIEW"), decision_reason=p.get("decision_reason", "")))
with open(OLD, "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows), "with CoinGecko facts:", sum(1 for r in rows if r["coingecko_id"]),
      "with >=1 review topic:", sum(1 for r in rows if r["review_topics"]))
