import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
CFG = {f"{k}_K{K}": dict(kind=k, K_min=K) for k in ("touch", "spring") for K in (0, 2)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-01_fresh_level_1h", CFG, years)
