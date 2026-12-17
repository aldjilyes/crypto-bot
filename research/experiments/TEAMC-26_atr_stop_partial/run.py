import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, kind="reclaim")
CFG = {"atr0.5": dict(base, atr_k=0.5), "atr1.0": dict(base, atr_k=1.0), "part1R": dict(base, partial_R=1.0), "atr0.5_part1R": dict(base, atr_k=0.5, partial_R=1.0)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-26_atr_stop_partial", CFG, years)
