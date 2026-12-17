import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=24, w=3, B=0.10, bx=0.01, LB=2160, rtf=24, rw=3, N=1, kind="bo", bstop=0.02, buf=0.005, target="R", tp_R=3.0, hold_h=168)
CFG = {"bo": base, "bo_q5": dict(base, bo_r24_max=0.05), "bo_v2": dict(base, vspike=2.0), "bo_v2_q5": dict(base, vspike=2.0, bo_r24_max=0.05)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-07_breakout_daily_quiet", CFG, years, build=tc.build_breakout)
