import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"U1": dict(stop_pct=0.06, tp_pct=0.04, max_hold_min=360), "U2": dict(stop_pct=0.06, max_hold_min=720)}
GRID = [(S, x) for S in (0.015, 0.025) for x in ("U1", "U2")]
def signals(year, S):
    r1 = tb.ret(1); mm = tb.market_median(r1); beta = tb.rolling_beta(r1, mm)
    a, b = tb.year_rows(year); EL = tb.elig(); Q = tb.qv24(); out = []; last = -10**9
    for k in range(a, b):
        if not (mm[k] <= -S) or k - last < 6: continue
        ov = r1[k] - beta[k] * mm[k]
        msk = EL[k] & (Q[k] >= 10e6) & (beta[k] >= 0.8) & ~np.isnan(ov) & (ov <= -0.02)
        if not msk.any(): continue
        j = int(np.argmin(np.where(msk, ov, np.inf))); out.append((int(tb.close_min(k)), tb.SYMS[j], float(-ov[j]))); last = k
    return out
if __name__ == "__main__": tb.main("TEAMB-07", GRID, X, signals, lambda S, x: f"S={S},{x}")
