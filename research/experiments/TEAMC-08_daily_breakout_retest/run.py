import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=24, w=3, B=0.10, bx=0.01, LB=2160, rtf=24, rw=3, N=168, tolr=0.02, buf=0.005)
CFG = {}
for k in ("retest", "retest_hold"):
    CFG[f"{k}_3R"] = dict(base, kind=k, target="R", tp_R=3.0, hold_h=168)
    CFG[f"{k}_trail"] = dict(base, kind=k, target=None, arm_R=1.0, trail=0.10, hold_h=504)
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-08_daily_breakout_retest", CFG, years, build=tc.build_breakout)
