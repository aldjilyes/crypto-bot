import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=4, w=3, B=0.05, bx=0.01, LB=1440, rtf=4, rw=3, N=48, tolr=0.01, buf=0.005, target="R", tp_R=3.0, hold_h=72, trend=("tr1200", 0.0))
CFG = {}
for k in ("retest", "retest_hold"):
    CFG[k] = dict(base, kind=k); CFG[f"{k}_btc"] = dict(base, kind=k, btc_up=True)
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-18_breakout_retest_trend", CFG, years, build=tc.build_breakout)
