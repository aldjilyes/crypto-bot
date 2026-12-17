import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
b4 = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, round_lvl=0.005); b1 = dict(round_lvl=0.005)
CFG = {}
for k in ("touch", "reclaim"):
    CFG[f"{k}_4h"] = dict(b4, kind=k); CFG[f"{k}_1h"] = dict(b1, kind=k)
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-14_round_number_support", CFG, years)
