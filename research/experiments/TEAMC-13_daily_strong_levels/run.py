import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, hold_h=168, N=12)
CFG = {}
for k in ("reclaim", "confirm"):
    CFG[f"{k}_RR1"] = dict(base, kind=k, RR_min=1); CFG[f"{k}_K1"] = dict(base, kind=k, K_min=1)
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-13_daily_strong_levels", CFG, years)
