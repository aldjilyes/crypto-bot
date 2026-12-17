import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
base = dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, kind="reclaim", btc_up=True)
CFG = {"btc": base, "btc_v4": dict(base, vmax=4.0), "btc_liq": dict(base, qv_min=2e6, qv_max=5e7), "btc_v4_liq": dict(base, vmax=4.0, qv_min=2e6, qv_max=5e7)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-05_4h_btc_regime", CFG, years)
