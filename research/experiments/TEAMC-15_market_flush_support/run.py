import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
b4 = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, btc72_max=-0.03)
bd = dict(tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, hold_h=168, N=12, btc72_max=-0.03)
CFG = {"4h_reclaim": dict(b4, kind="reclaim"), "4h_confirm": dict(b4, kind="confirm"), "1d_reclaim": dict(bd, kind="reclaim"), "1d_confirm": dict(bd, kind="confirm")}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-15_market_flush_support", CFG, years)
