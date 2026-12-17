import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
CFG = {f"{k}_{c}": dict(kind=k, conf=c) for k in ("touch", "spring") for c in ("dlow", "dany")}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-23_htf_confluence_1h", CFG, years)
