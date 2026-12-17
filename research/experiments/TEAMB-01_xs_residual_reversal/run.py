import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"X1": dict(stop_pct=0.06, tp_pct=0.06, max_hold_min=1440), "X2": dict(stop_pct=0.06, max_hold_min=1440)}
GRID = [(T, x) for T in (0.10, 0.20) for x in ("X1", "X2")]
def signals(year, T):
    r24 = tb.ret(24); mm = tb.market_median(r24); a, b = tb.year_rows(year)
    rows = [k for k in range(a, b) if tb.close_min(k) % 240 == 0]
    resid = r24 - mm[:, None]
    mask = tb.elig() & (tb.qv24() >= 5e6) & (tb.age_days() >= 30) & ~np.isnan(resid) & (resid <= -T)
    sel = tb.topk_per_row(resid, mask, rows, best="min", cooldown_h=24)
    return [(int(tb.close_min(k)), tb.SYMS[j], -s) for k, j, s in sel]
if __name__ == "__main__":
    year = int(sys.argv[1]); cfgs = GRID if len(sys.argv) < 3 else [GRID[int(i)] for i in sys.argv[2].split(",")]
    res = {}; cache = {}
    for T, x in cfgs:
        if T not in cache: cache[T] = signals(year, T)
        res[f"T={T},{x}"] = tb.simulate(cache[T], X[x])
    tb.save("TEAMB-01", year, res)
