"""Aggregate results/summary/*.json into results/table.md and results/table.csv."""
import json, glob, os
from pathlib import Path
H = Path(__file__).resolve().parent; rows = []; md = []
hdr = "| Strategy | TF | Loaded | Pairs ok | " + " | ".join(f"{y} n / gross / net / win / PF / maxCL / acct" for y in ("2023", "2024", "2025")) + " | Pass | 2026 n / gross / net / PF / acct |"
md += [hdr, "|" + "---|" * (hdr.count("|") - 1)]
def cell(v):
    if not v or not v.get("n"): return "0"
    pf = v["pf"]; pf = "inf" if pf == float("inf") else f"{pf:.2f}"
    return f"{v['n']} / {v['gross_mean_pct']:+.2f} / {v['net_mean_pct']:+.2f} / {v['win_pct']:.0f} / {pf} / {v['max_consec_losses']} / {v['acct_end']:.2f}"
for f in sorted(glob.glob(str(H / "results/summary/*.json")), key=lambda x: os.path.basename(x).lower()):
    s = json.load(open(f)); n = s["strategy"]
    if s.get("skipped"):
        md.append(f"| {n} | – | skipped: {s['skipped']} |" + " |" * 6); rows.append(dict(strategy=n, status="skipped", note=s["skipped"])); continue
    if not s.get("loaded"):
        md.append(f"| {n} | – | **failed**: {s.get('error','')[:140]} |" + " |" * 6); rows.append(dict(strategy=n, status="failed", note=s.get("error"))); continue
    y = s.get("years", {}); pe = len(s.get("pair_errors", {}))
    pok = f"{s['n_pairs_ok']}/{s['n_pairs_ok'] + pe}"
    md.append(f"| {n} | {s['timeframe']} | yes ({s['path']}) | {pok} | " + " | ".join(cell(y.get(k)) for k in ("2023", "2024", "2025"))
              + f" | {'**PASS**' if y.get('pass') else 'no'} | {cell(y.get('2026')) if y.get('pass') else '(not judged) ' + cell(y.get('2026'))} |")
    r = dict(strategy=n, status="ok", tf=s["timeframe"], pairs_ok=s["n_pairs_ok"], pair_errors=pe, passed=y.get("pass"))
    for k in ("2023", "2024", "2025", "2026"):
        for m in ("n", "gross_mean_pct", "net_mean_pct", "win_pct", "pf", "max_consec_losses", "acct_end"):
            r[f"{k}_{m}"] = (y.get(k) or {}).get(m)
    rows.append(r)
open(H / "results/table.md", "w").write("\n".join(md) + "\n")
import csv
keys = sorted({k for r in rows for k in r}, key=lambda k: (k[0].isdigit(), k))
with open(H / "results/table.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rows]
print("\n".join(md))
