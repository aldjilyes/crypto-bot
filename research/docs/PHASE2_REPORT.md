# Phase 2 Report — Historical Universe, Draft Sharia Registry, Data Architecture
Date: 2026-12-16. Status: **awaiting user approval.**

No strategies, indicators or profitability tests were run, and no trading of any kind took place. Wake v2 and dead6 are unchanged, and `research/audit/` was not modified.

## 1. Historical universe coverage
**Sources (official, public):**
- `data-api.binance.vision/api/v3/exchangeInfo`: snapshot 2026-12-16, giving current status and filters.
- `/api/v3/klines?interval=1d`: full daily trading history per pair. It also serves BREAK (halted or delisted) pairs.
- `data.binance.vision`: monthly archives, checked with HEAD requests.

**Outputs:**
- `historical_universe/all_spot_pairs.csv`: all 3,773 spot pairs, every quote asset (1,395 TRADING, 2,378 BREAK).
- `historical_universe/usdt_pairs_history.csv`: one row per USDT pair (the trading pair level) with:
  - first trade day;
  - last trade day (BREAK pairs only);
  - day count and missing days;
  - each gap with the price ratio across it;
  - flags and migration candidates;
  - liquidity;
  - current min notional, step and tick size;
  - archive months and archive check.
- Pair vs project: pairs live in `historical_universe/`; projects (base assets) live in `halal_registry/registry.csv`, linked by `base`.

**How dates are defined, and confidence:**

| Field | Definition | Confidence |
|---|---|---|
| Listing | First daily candle with trades | HIGH for the start of trading. The official announcement date is not recorded. |
| Delisting | Last daily candle of a BREAK pair | MEDIUM. This is the last trade, not the official delisting notice. |
| TRADING pairs | No delisting date | — |

**Symbol changes, migrations, redenominations: detected candidates only, not verified.**
- `PRICE_DISCONTINUITY_AT_GAP` (10 pairs): a gap in trading with a >5× or <0.2× price jump across it. Example: LUNAUSDT, gap 2022-05-14..05-30, price ratio about 2×10⁴. This is consistent with a different asset trading under the same symbol.
- `LONG_GAP_POSSIBLE_SYMBOL_REUSE` (7 pairs, including FTT, CVC and USDC): a gap of 90 days or more.
- `PRICE_JUMP_NO_GAP` (17 pairs, mostly leveraged DOWN tokens): consistent with redenomination.
- `UNIT_PREFIX_MULTIPLIER` (4 pairs: 1000CAT, 1000CHEEMS, 1000SATS, 1MBABYDOGE).
- `migration_candidates` (6, all **LOW confidence**): a BREAK pair ending within 7 days of a similarly named new pair starting. For example STRAT→STRAX, BCHABC→BCH, GAL→G, POLY→POLYX. Some are clearly false matches (D→AMDB).
- None of these is confirmed. Binance announcements were **not** parsed. No dates were invented.

## 2. Active and delisted counts (USDT pairs)

| | Count |
|---|---|
| USDT pairs in exchangeInfo | **800** |
| TRADING | **542** |
| BREAK (delisted or halted) | **258** |
| Traded at some point between 2023-01 and 2026-11 | **707** (531 TRADING, 176 BREAK) |
| Leveraged-token pairs (UP/DOWN/BULL/BEAR) | 49 |
| Pairs with internal trading gaps | 22 |

**First trade year:** 2017: 6, 2018: 18, 2019: 68, 2020: 158, 2021: 127, 2022: 40, 2023: 58, 2024: 63, 2025: 102, 2026: 160.

**BREAK pairs by last trade year:** 2018: 2, 2019: 3, 2020: 19, 2021: 20, 2022: 38, 2023: 23, 2024: 46, 2025: 51, 2026: 56.

## 3. Missing historical information
- **Pairs removed entirely from exchangeInfo cannot be enumerated.** The S3 bucket listing host is blocked here. This is a residual survivorship risk; the earliest years are the most affected.
- **Official listing and delisting announcement dates are not recorded.** Only first and last trade dates are.
- **Historical exchange filters are unknown.** Min notional, lot size and tick size are known for today only.
- **Historical bid/ask spread and order-book depth are not available** in the public spot archives.
- **Symbol changes are detected candidates, not verified facts.**
- 12 pairs listed in Dec 2026 have no monthly archive yet. USDSOLDUSDT (BREAK, 2019–2020) has no archive at all.

## 4. Draft Sharia registry
- **File:** `halal_registry/registry.csv`, one row per project (800 base assets).
- **Fields:**
  - symbol, project name, CoinGecko id;
  - project category;
  - economic purpose, as stated by the source;
  - activity info (homepage, platform, genesis date);
  - sources with fetch date;
  - Binance USDT pairs with their periods;
  - review topics;
  - proposed review notes;
  - review date, reviewer, review source;
  - **status**;
  - decision reason.
- **Status:** all **800 = PENDING_REVIEW**. The builder never sets any other status. It preserves decisions the user enters (status, reviewer, date, source, reason) across rebuilds.
- **Review topics:** these are questions to check, **not rulings**. They are generated only from source categories, for example lending or interest, yield and staking, gambling or prediction markets, derivatives, stablecoin reserves, tokenized assets, meme, fan token, exchange token, and leveraged products.
- **Facts collection:**
  - `halal_registry/enrich_coingecko.py` runs in GitHub Actions on CoinGecko's public API, with a resumable cache in `coingecko_raw.json`.
  - Binance pairs are mapped to CoinGecko ids only through CoinGecko's own Binance ticker list. Coins are not matched by ticker guessing.
  - At the time of writing: **537 of 800 bases mapped**. The unmapped ones are mostly delisted; their facts must be collected manually.
  - The run completed on 2026-12-16; the registry was rebuilt from its cache.
- **Statistics after enrichment (2026-12-16 20:40 UTC):**
  - 800 projects, all **PENDING_REVIEW**.
  - 537 have CoinGecko facts. 263 are unmapped, mostly delisted; their facts must be collected manually.
  - 342 have at least one review topic. Counts per topic (one project can have several):

    | Review topic | Projects |
    |---|---|
    | Tokenized / real-world assets | 149 |
    | Leveraged token | 49 |
    | Yield / staking | 43 |
    | Exchange token | 36 |
    | Meme | 33 |
    | Stablecoin | 26 |
    | Derivatives / leverage | 21 |
    | Fan token | 12 |
    | Lending / borrowing | 11 |
    | Gambling / prediction markets | 2 |
    | Insurance | 1 |

  - 243 projects have facts but no topic triggered. No topic is **not** an approval; they still need review.
  - The topic patterns are broad. For example, 'real world asset' categories include tokenized stocks and also commodity and infrastructure projects.

## 5. Data availability matrix
**File:** `data_coverage/coverage_matrix.csv`. One row per USDT pair with:
- listing period and delisting period;
- archive availability for 1m / 5m / 15m / 1h (range of first to last archived month, HEAD-checked);
- missing periods;
- local cache;
- quality status;
- flags.

| Quality status | Pairs | Meaning |
|---|---|---|
| OK | 749 | Continuous daily trading, archived |
| REVIEW_CONTINUITY | 34 | Possible symbol reuse or redenomination (see §1) |
| GAPS | 5 | Internal trading gaps (AEUR, BCC, ETHBEAR, ETHBULL, KEY) |
| NOT_ARCHIVED_YET | 11 | Listed in Dec 2026 |
| NOT_ARCHIVED | 1 | USDSOLD |

- **Archive by interval:** 1m 788, 5m 788, 15m 788, 1h 788 pairs. Wherever a pair is archived, all four intervals exist.
- **Locally held today:** hourly 2024+ for 490 bases (sandbox only, informational); 1m in short trade windows only.
- **Size estimate for Phase 3:** 707 pairs and 19,134 symbol-months (2023-01..2026-11). At about 1.2 MB per 1m month that is **about 23 GB zipped** for 1m. The 5m, 15m and 1h intervals together add roughly 35 % more.
- **Exact missing minutes per month:** produced by `pipeline/validate.py` once data is downloaded. The pipeline test files showed 0 missing, duplicate or invalid bars.

## 6. Download architecture

| Component | What it does |
|---|---|
| `pipeline/download.py` | One task = (pair, interval, month). Downloads the `.CHECKSUM` first, then the zip, and checks sha256. Writes atomically (`.part` then rename). Retries with backoff; HTTP 404 is recorded as `NOT_IN_ARCHIVE`. Append-only manifest; verified files are never re-downloaded. `--shard i/N` uses a stable hash of the pair name, so reruns hit the same manifest. `--max-minutes` gives a clean stop inside the Actions limit. `--trust-manifest` lets later runs skip months already packed into a release. |
| `pipeline/validate.py` | Normalizes timestamps (spot archives use microseconds from 2025). Checks duplicates, non-monotonic rows, missing bars, OHLC sanity and zero-volume bars. Writes `data_coverage/integrity_*.csv`. |
| `pipeline/pack_release.py` | Packs new raw zips into tar parts **< 1.9 GB** (GitHub's limit is 2 GiB per asset). Keeps `data_coverage/release_index/*.json` (which month is in which part) and never packs a file twice. |
| `.github/workflows/data_download.yml` | Manual trigger only. 8 shards, at most 4 in parallel. Per shard: download (240 min cap, job limit 350 min), validate, pack, upload to release `data-<interval>-v1`, commit manifests and reports. **Not run. It waits for Phase 3 approval and for the registry filter.** |

Raw data is never committed to git; it lives on the runner disk, then in release assets. Phase 3 will download only pairs whose project is APPROVED in the registry, plus BTC as the market reference.

## 7. Known limitations
- No enumeration of fully removed pairs (§3).
- No historical spread, depth or filters.
- Delisting date = last trade.
- Symbol reuse and migrations are flagged but not verified.
- CoinGecko descriptions are the project's own claims, not independent evidence.
- CoinGecko has no records for many delisted coins.
- The free CoinGecko API is slow, so enrichment takes hours.
- GitHub Actions: 6 h per job, 2 GiB per release asset, about 14 GB runner disk, so shards must stay small.

## 8. Files created and validation results

| File | Validation |
|---|---|
| `historical_universe/build_universe.py`, `usdt_pairs_history.csv`, `all_spot_pairs.csv`, `build_meta.json` | 800/800 USDT pairs have daily history (0 empty). 0 duplicate or non-monotonic days. Archive check: 788 pairs OK. |
| `data_coverage/build_matrix.py`, `coverage_matrix.csv` | 800 rows; status counts above. |
| `pipeline/download.py`, `validate.py`, `pack_release.py` | Test on BTCUSDT, GLMRUSDT (delisting) and LUNAUSDT (reused symbol), 1m, 2025-01..02, results below. |
| `data_coverage/pipeline_test_integrity_1m.csv` | Output of that test. |
| `.github/workflows/data_download.yml`, `enrich_registry.yml` | YAML parsed OK. The enrichment workflow ran once; its first run failed on an empty homepage field, and the fix is committed and the run restarted. |
| `halal_registry/build_registry.py`, `enrich_coingecko.py`, `registry.csv` | 800 rows, all PENDING_REVIEW. |

**Pipeline test results:**
- 6/6 files checksum-verified.
- 44,640 rows in each January file and 40,320 in each February file; 0 gaps, 0 duplicates, 0 bad OHLC.
- A rerun skipped all 6 files.
- After one file was deleted, only that file was downloaded again.
- Packing was deduplicated: a second pack produced no new part.
