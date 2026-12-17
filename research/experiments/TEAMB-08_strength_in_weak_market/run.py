import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"Q1": dict(stop_pct=0.06, max_hold_min=1440), "Q2": dict(stop_pct=0.06, arm_pct=0.06, trail_pct=0.06, max_hold_min=4320)}
GRID = [(R, x) for R in (0.05, 0.15) for x in ("Q1", "Q2")]
def signals(year, R):
    r24 = tb.ret(24); mm = tb.market_median(r24); a, b = tb.year_rows(year)
    rows = [k for k in range(a, b) if tb.close_min(k) % 240 == 0 and mm[k] <= -0.02]
    mask = tb.elig() & (tb.qv24() >= 5e6) & (tb.age_days() >= 30) & ~np.isnan(r24) & (r24 >= R) & (r24 <= 0.60)
    sel = tb.topk_per_row(r24, mask, rows, best="max", cooldown_h=72)
    return [(int(tb.close_min(k)), tb.SYMS[j], s) for k, j, s in sel]
if __name__ == "__main__": tb.main("TEAMB-08", GRID, X, signals, lambda R, x: f"R={R},{x}")
