import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"Z1": dict(stop_pct=0.05, tp_pct=0.05, max_hold_min=720), "Z2": dict(stop_pct=0.05, arm_pct=0.03, trail_pct=0.025, max_hold_min=1440)}
GRID = [(D, x) for D in (0.06, 0.12) for x in ("Z1", "Z2")]
def signals(year, D):
    a, b = tb.year_rows(year); lo = a - 30
    sl = slice(lo, b)
    c = np.asarray(tb.P("c")[sl], np.float64); o = np.asarray(tb.P("o")[sl], np.float64)
    qv = np.nan_to_num(np.asarray(tb.P("qv")[sl], np.float64)); tbq = np.nan_to_num(np.asarray(tb.P("tbq")[sl], np.float64))
    n = len(c); r6 = np.full_like(c, np.nan); r6[6:] = c[6:] / c[:-6] - 1
    q3 = np.full_like(c, np.nan); t3 = np.full_like(c, np.nan)
    cq = np.cumsum(qv, 0); ct = np.cumsum(tbq, 0)
    q3[4:] = cq[3:-1] - cq[:-4]; t3[4:] = ct[3:-1] - ct[:-4]          # rows k-3..k-1
    mq = np.full_like(c, np.nan); mq[25:] = (cq[24:-1] - cq[:-25]) / 24   # rows k-24..k-1
    with np.errstate(all="ignore"):
        tb3 = t3 / q3; tbk = tbq / qv; ratio = qv / mq
    m = (r6 <= -D) & (tb3 <= 0.45) & (tbk >= 0.58) & (c > o) & (ratio >= 1.5) & (tb.qv24()[sl] >= 2e6) & tb.elig()[sl]
    m[:30] = False
    sel = tb.topk_per_row(np.nan_to_num(ratio), m, range(30, n), best="max", cooldown_h=24)
    return [(int(tb.close_min(k + lo)), tb.SYMS[j], s) for k, j, s in sel]
if __name__ == "__main__": tb.main("TEAMB-03", GRID, X, signals, lambda D, x: f"D={D},{x}")
