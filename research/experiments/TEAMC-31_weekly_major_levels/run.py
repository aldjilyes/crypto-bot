import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=168, w=2, B=0.20, tol=0.01, LB=8760, rtf=168, rw=2, hold_h=168, N=12)
CFG = {k: dict(base, kind=k) for k in ("touch", "spring", "reclaim", "confirm")}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-31_weekly_major_levels", CFG, years)
