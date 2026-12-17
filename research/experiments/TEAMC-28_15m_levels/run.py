import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
tc.use_15m()
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=1, w=4, B=0.02, tol=0.004, LB=384, rtf=1, rw=4, sd=0.005, maxsweep=0.03, buf=0.003, smin=0.01, smax=0.05, hold_h=24, N=4)
CFG = {f"{k}_q{int(q/1e6)}M": dict(base, kind=k, qv_min=q) for k in ("touch", "spring") for q in (2e6, 1e7)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-28_15m_levels", CFG, years)
