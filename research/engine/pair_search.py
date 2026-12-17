"""Systematic search (user: 'restart until you find a solution'): every pair of indicators, every decile x decile cell.
A cell passes only if, in EACH of 2024, 2025 and 2026 separately: n >= 300, distinct days >= 30, hit(+5 before -3, 24h) >= 46 %.
Decile edges come from 2026 only. All cells tested are counted (multiple-testing record)."""
import sys, os, json, numpy as np, pandas as pd, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("th", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ta_history_lib.py"))
def hist_feats(*a):
    import ta_history_lib as T; return T.hist_feats(*a)
D = {}
for y in (2024, 2025, 2026):
    z = np.load(f"/home/claude/bd/ta/{y}.npz"); F = np.hstack([z["F"], hist_feats(z["sym"], z["hour"], z["Y"], z["G"])])
    D[y] = (np.nan_to_num(F, nan=-1, posinf=0, neginf=0), z["Y"].astype(np.int8), (z["hour"] // 24).astype(np.int32))
feat = list(np.load("/home/claude/bd/ta/2026.npz")["feat"]) + ["hit30", "hit90", "move5_share30", "move5_days30", "age_days"]
nf = len(feat); edges = [np.unique(np.quantile(D[2026][0][:, j], np.linspace(0, 1, 11))[1:-1]) for j in range(nf)]
B = {y: np.stack([np.searchsorted(edges[j], D[y][0][:, j], side="right") for j in range(nf)], 1).astype(np.int8) for y in D}
found = []; tested = 0
for a, b in itertools.combinations(range(nf), 2):
    ok = None; stats = {}
    for y in (2026, 2025, 2024):
        Y = D[y][1]; day = D[y][2]; code = B[y][:, a].astype(np.int32) * 16 + B[y][:, b]
        df = pd.DataFrame(dict(c=code, y=Y, d=day)); g = df.groupby("c").agg(n=("y", "size"), hit=("y", "mean"), days=("d", "nunique"))
        good = set(g.index[(g.n >= 300) & (g.days >= 30) & (g.hit >= float(os.environ.get("TH", "0.46")))])
        stats[y] = g; ok = good if ok is None else ok & good
        if not ok: break
    tested += 121
    for c in (ok or []):
        found.append(dict(f1=feat[a], bin1=int(c // 16), f2=feat[b], bin2=int(c % 16),
                          **{f"{y}": (int(stats[y].loc[c, "n"]), round(float(stats[y].loc[c, "hit"]) * 100, 1), int(stats[y].loc[c, "days"])) for y in (2024, 2025, 2026)}))
print("feature pairs", nf * (nf - 1) // 2, "cells tested ~", tested, "passing all 3 years:", len(found))
for f in sorted(found, key=lambda x: -min(x["2024"][1], x["2025"][1], x["2026"][1]))[:25]: print(f)
json.dump(dict(tested=tested, found=found, edges={feat[j]: edges[j].tolist() for j in range(nf)}), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../experiments/TA-STUDY_2024_2026/pair_search_th" + os.environ.get("TH", "0.46") + ".json"), "w"), indent=1)
