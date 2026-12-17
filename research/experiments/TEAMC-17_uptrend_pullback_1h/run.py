import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(trend=("tr480", 0.0))
CFG = {f"{k}_Y{Y}": dict(base, kind=k, d7_min=-Y / 100) for k in ("touch", "spring") for Y in (8, 15)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-17_uptrend_pullback_1h", CFG, years)
