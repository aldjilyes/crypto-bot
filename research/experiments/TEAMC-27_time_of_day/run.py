import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
b4 = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, hours=(6, 18))
bd = dict(tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, hold_h=168, N=12, hours=(6, 18))
CFG = {"4h_touch": dict(b4, kind="touch"), "4h_reclaim": dict(b4, kind="reclaim"), "1d_reclaim": dict(bd, kind="reclaim"), "1d_confirm": dict(bd, kind="confirm")}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-27_time_of_day", CFG, years)
