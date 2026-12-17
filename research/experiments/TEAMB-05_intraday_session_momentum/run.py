import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
GRID = [((M, E), f"E{E}") for M in (0.05, 0.10) for E in (12, 14)]
X = {"E12": dict(stop_pct=0.05, max_hold_min=9 * 60), "E14": dict(stop_pct=0.05, max_hold_min=7 * 60)}
def signals(year, p):
    M, E = p; a, b = tb.year_rows(year)
    o = tb.P("o"); c = tb.P("c"); EL = tb.elig(); Q = tb.qv24(); out = []
    st = np.array([tb.U[s]["start"] for s in tb.SYMS])
    d_first = (tb.ymin(year) - tb.H0) // 60; d_last = (tb.ymin(year + 1) - tb.H0) // 60
    for r0 in range(d_first, d_last, 24):          # r0 = row of 00:00-01:00 UTC
        k = r0 + E - 1; m = int(tb.close_min(k))
        with np.errstate(all="ignore"): rs = np.asarray(c[k], np.float64) / np.asarray(o[r0], np.float64) - 1
        mask = EL[k] & (Q[k] >= 5e6) & ((m - st) / 1440 >= 7) & ~np.isnan(rs) & (rs >= M) & (np.asarray(c[k]) > np.asarray(o[k]))
        if not mask.any(): continue
        j = int(np.argmax(np.where(mask, rs, -np.inf))); out.append((m, tb.SYMS[j], float(rs[j])))
    return out
if __name__ == "__main__": tb.main("TEAMB-05", GRID, X, signals, lambda p, x: f"M={p[0]},E={p[1]}")
