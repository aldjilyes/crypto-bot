import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
tc.use_15m()
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=16, w=3, B=0.05, tol=0.01, LB=5760, rtf=16, rw=3, N=24)
CFG = {f"{k}_q{q}": dict(base, kind=k, qv_min=q * 1e6) for k in ("reclaim", "confirm") for q in (0.5, 5)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-29_4h_level_15m_entry", CFG, years)
