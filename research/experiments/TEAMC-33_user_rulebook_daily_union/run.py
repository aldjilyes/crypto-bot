import sys; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
years = [int(y) for y in sys.argv[1].split(",")]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
bd = dict(r24_max=0.05, btc_up=True, trend=("tr1200", 0.0), tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, hold_h=168, N=12)
def union(cfg): return tc.build_support(dict(cfg, kind="reclaim")) + tc.build_support(dict(cfg, kind="confirm"))
CFG = {"union_q0.5": dict(bd, qv_min=5e5), "union_q2": dict(bd, qv_min=2e6)}
if only: CFG = {k: v for k, v in CFG.items() if k in only}
tc.run_configs("TEAMC-33_user_rulebook_daily_union", CFG, years, build=union)
