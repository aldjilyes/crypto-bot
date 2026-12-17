import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, N=12, kind="reclaim")
CFG = {"tp1.5R": dict(base, target="R", tp_R=1.5, hold_h=168), "tp2R": dict(base, target="R", tp_R=2.0, hold_h=168),
       "trail6": dict(base, target=None, arm_R=1.0, trail=0.06, hold_h=336), "res336": dict(base, hold_h=336)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-11_daily_reclaim_exits", CFG, years)
