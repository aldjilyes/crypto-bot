import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(VP=720, BW=0.01, HV=1.5, B=0.03, tol=0.005, sd=0.01, maxsweep=0.06, buf=0.005)
CFG = {}
for k in ("touch", "reclaim"):
    CFG[k] = dict(base, kind=k); CFG[f"{k}_btc"] = dict(base, kind=k, btc_up=True)
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-30_volume_profile_support", CFG, years, build=tc.build_vprofile)
