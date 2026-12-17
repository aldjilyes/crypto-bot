import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(W=720, width_max=0.4, sd=0.01, maxsweep=0.06, buf=0.005, rr_min=1.5)
CFG = {f"mid_{h}h": dict(base, tfrac=0.5, hold_h=h) for h in (72, 168)}
CFG.update({f"top_{h}h": dict(base, tfrac=0.9, hold_h=h) for h in (72, 168)})
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-21_range_low_spring", CFG, years, build=tc.build_range_spring)
