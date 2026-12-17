import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, KR_min=1, width=(0.06, 0.25), rr_min=1.5, hold_h=120)
CFG = {f"{k}_K{K}": dict(base, kind=k, K_min=K) for k in ("touch", "reclaim") for K in (0, 1)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-09_range_trading_4h", CFG, years)
