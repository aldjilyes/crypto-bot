"""Pack newly downloaded raw zips into tar parts below GitHub's 2 GiB release-asset limit (default 1.9 GB) and write
an index (which monthly files are inside which part, with sha256). Files listed in an existing index are skipped.
Usage: python3 pipeline/pack_release.py <tag-prefix e.g. 1m_shard03> [max_bytes]"""
import json, os, sys, tarfile, glob, time
ROOT = os.path.expanduser(os.environ.get("DATA_ROOT", "~/binance_data")); prefix = sys.argv[1]
MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 1_900_000_000
IDX = f"data_coverage/release_index/{prefix}.json"; os.makedirs(os.path.dirname(IDX), exist_ok=True)
idx = json.load(open(IDX)) if os.path.exists(IDX) else {"parts": {}}
packed = {f for p in idx["parts"].values() for f in p["files"]}
files = sorted(f for f in glob.glob(f"{ROOT}/raw/**/*.zip", recursive=True) if os.path.relpath(f, ROOT) not in packed)
os.makedirs(f"{ROOT}/out", exist_ok=True); part = len(idx["parts"]); cur = None; size = 0; made = []
for f in files:
    s = os.path.getsize(f)
    if cur is None or size + s > MAX:
        if cur: cur.close()
        name = f"{prefix}_part{part:03d}_{time.strftime('%Y%m%d')}.tar"; cur = tarfile.open(f"{ROOT}/out/{name}", "w")
        idx["parts"][name] = {"files": []}; made.append(name); part += 1; size = 0
    rel = os.path.relpath(f, ROOT); cur.add(f, arcname=rel); idx["parts"][name]["files"].append(rel); size += s
if cur: cur.close()
json.dump(idx, open(IDX, "w"), indent=0); print("\n".join(made))
