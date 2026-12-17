import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, trend2=("tr480", 0.0))
CFG = {f"{k}_X{int(X*100)}": dict(base, kind=k, trend=("tr1200", X)) for k in ("touch", "reclaim") for X in (0.10, 0.20)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-16_uptrend_pullback_4h", CFG, years)
