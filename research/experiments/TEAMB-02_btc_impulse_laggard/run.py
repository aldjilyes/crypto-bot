import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"Y1": dict(stop_pct=0.04, max_hold_min=120), "Y2": dict(stop_pct=0.04, max_hold_min=360)}
GRID = [(G, x) for G in (0.01, 0.02) for x in ("Y1", "Y2")]
def signals(year, G):
    r1 = tb.ret(1); jb = tb.SYMS.index("BTCUSDT"); rb = r1[:, jb]
    beta = tb.rolling_beta(r1, rb)
    a, b = tb.year_rows(year); rows = [k for k in range(a, b) if rb[k] >= G]
    lag = beta * rb[:, None] - r1
    mask = tb.elig() & (tb.qv24() >= 10e6) & (beta >= 1.0) & ~np.isnan(lag) & (lag >= 0.5 * rb[:, None])
    mask[:, jb] = False
    sel = tb.topk_per_row(lag, mask, rows, best="max", cooldown_h=6)
    return [(int(tb.close_min(k)), tb.SYMS[j], s) for k, j, s in sel]
if __name__ == "__main__": tb.main("TEAMB-02", GRID, X, signals, lambda G, x: f"G={G},{x}")
