"""Analyze ta_study output: per-feature decile hit rates; decision tree trained on first part, tested on later part / other years."""
import sys, numpy as np, json
from sklearn.tree import DecisionTreeClassifier, export_text
def load(y):
    z = np.load(f"/home/claude/bd/ta/{y}.npz", allow_pickle=False); return z["F"], z["Y"], z["G"], z["hour"], list(z["feat"])
if __name__ == "__main__":
    y = int(sys.argv[1]); F, Y, G, H, feat = load(y); F = np.nan_to_num(F, nan=0.0, posinf=0, neginf=0)
    print("base hit %.1f%% n %d | breakeven ~44%% for +5/-3 with ~0.5%% costs" % (Y.mean() * 100, len(Y)))
    best = []
    for j, f in enumerate(feat):
        q = np.quantile(F[:, j], np.linspace(0, 1, 11)); b = np.clip(np.searchsorted(q[1:-1], F[:, j], side="right"), 0, 9)
        rates = [Y[b == k].mean() * 100 if (b == k).any() else np.nan for k in range(10)]
        best.append((np.nanmax(rates), f, [round(r, 1) for r in rates]))
    for r, f, rr in sorted(best, reverse=True)[:12]: print("%-16s top-decile %.1f%% | deciles %s" % (f, r, rr))
    split = np.quantile(H, 0.55); tr = H <= split; te = H > split
    for depth in (3, 4):
        m = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=3000, random_state=0).fit(F[tr], Y[tr])
        p_tr = m.predict_proba(F[tr])[:, 1]; p_te = m.predict_proba(F[te])[:, 1]
        for thr in (0.35, 0.40, 0.44):
            s1 = p_tr >= thr; s2 = p_te >= thr
            print(f"tree d{depth} thr {thr}: train n {s1.sum()} hit {Y[tr][s1].mean()*100 if s1.any() else float('nan'):.1f}% | test n {s2.sum()} hit {Y[te][s2].mean()*100 if s2.any() else float('nan'):.1f}%")
        if depth == 3: print(export_text(m, feature_names=feat, decimals=3))
