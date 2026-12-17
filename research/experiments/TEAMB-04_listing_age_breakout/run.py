import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"W1": dict(stop_pct=0.06, tp_pct=0.12, max_hold_min=4320), "W2": dict(stop_pct=0.06, arm_pct=0.06, trail_pct=0.06, max_hold_min=4320)}
GRID = [(DD, x) for DD in (0.30, 0.50) for x in ("W1", "W2")]
D2023 = tb.ymin(2023)
def signals(year, DD):
    nd = tb.NH // 24; sig = []
    lo, hi = tb.ymin(year), tb.ymin(year + 1)
    for j, s in enumerate(tb.SYMS):
        st = tb.U[s]["start"]
        if st < D2023 or st >= hi or st + 61 * 1440 < lo: continue    # listing must be inside the data (>= 2023-01-01)
        c = np.asarray(tb.P("c")[:, j], np.float64).reshape(nd, 24); h = np.asarray(tb.P("h")[:, j], np.float64).reshape(nd, 24)
        q = np.nan_to_num(np.asarray(tb.P("qv")[:, j], np.float64)).reshape(nd, 24)
        valid = (~np.isnan(c)).sum(1) >= 20
        last = np.where(~np.isnan(c), np.arange(24)[None, :], -1).max(1)
        dc = np.where(last >= 0, c[np.arange(nd), np.maximum(last, 0)], np.nan)
        with np.errstate(all="ignore"): dh = np.nanmax(h, 1)
        dq = q.sum(1); d0 = (st - tb.H0) // 1440
        ath = -np.inf; lastsig = -10**9; best = []
        for d in range(max(d0, 0), nd):
            dend = tb.H0 + (d + 1) * 1440; age = (dend - st) / 1440
            if age > 60: break
            if d > d0 and valid[d] and valid[d - 1] and age >= 3 and lo <= dend < hi:
                if (dc[d] <= (1 - DD) * ath and dc[d] > dh[d - 1] and dq[d] >= dq[d - 1] and dq[d] >= 2e6
                        and d - lastsig >= 5 and tb.elig()[min(tb.row_of_close(dend), tb.NH - 1), j]):
                    sig.append((dend, s, dq[d] / max(dq[d - 1], 1))); lastsig = d
            if not np.isnan(dh[d]): ath = max(ath, dh[d])
    # same-day multiple -> largest volume ratio
    bym = {}
    for m, s, r in sig:
        if m not in bym or r > bym[m][2]: bym[m] = (m, s, r)
    return list(bym.values())
if __name__ == "__main__": tb.main("TEAMB-04", GRID, X, signals, lambda D, x: f"DD={D},{x}")
