"""Unit tests for sim.py on synthetic bars. Run: DATA_ROOT=/tmp/simtest python3 research/engine/tests/test_sim.py"""
import json, os, sys, numpy as np
os.environ.setdefault("DATA_ROOT", "/tmp/simtest"); R = os.environ["DATA_ROOT"]; os.makedirs(f"{R}/bars", exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import sim
def make(name, rows):                       # rows: list of (o,h,l,c) per minute starting at minute 1000
    A = np.array(rows, np.float32); np.save(f"{R}/bars/{name}_1m.npy", A)
    json.dump(dict(start_minute=1000), open(f"{R}/bars/{name}_meta.json", "w"))
    t = (np.arange(0, len(rows), 5) + 1000) * 60000
    np.savez(f"{R}/bars/{name}_5m.npz", t=t, o=t*0+1., h=t*0+1., l=t*0+1., c=t*0+1., qv=t*0+1e6, tbq=t*0, n=t*0)
    sim.Sym._cache.clear()
flat = (100, 100, 100, 100)
# 1 gap through stop: entry 100 at minute 1002; minute 1004 opens at 90 (stop 96) -> exit 90
make("GAP", [flat] * 4 + [(90, 91, 89, 90)] + [flat] * 5)
r = sim.simulate_exit("GAP", 1000, 0.04); assert r["entry"] == 100 and r["exit"] == 90 and r["reason"] == "stop", r
# 2 stop and target in the same bar -> stop first
make("BOTH", [flat] * 3 + [(100, 106, 95, 100)] + [flat] * 5)
r = sim.simulate_exit("BOTH", 1000, 0.04, tp_pct=0.05); assert r["reason"] == "stop" and r["exit"] == 96, r
# 3 target needs a trade strictly above
make("TOUCH", [flat] * 3 + [(100, 105, 100, 105)] + [(105, 105.2, 104, 105)] + [flat] * 3)
r = sim.simulate_exit("TOUCH", 1000, 0.04, tp_pct=0.05); assert r["reason"] == "target" and r["exit_min"] == 1004, r
# 4 arm + trail: peak 110 -> stop 104.5; then drop to 100 -> exit at 104.5 (bar open 106)
make("TRAIL", [flat] * 3 + [(100, 110, 100, 109)] + [(106, 106, 100, 101)] + [flat] * 3)
r = sim.simulate_exit("TRAIL", 1000, 0.04, arm_pct=0.05, trail_pct=0.05); assert r["reason"] == "trail" and abs(r["exit"] - 104.5) < 1e-6, r
# 5 delay: signal close at 1000 -> entry at open of minute 1002 (value 102)
make("DELAY", [(100,100,100,100), (101,101,101,101), (102,102,102,102)] + [(102,102,102,102)] * 5)
r = sim.simulate_exit("DELAY", 1000, 0.04, max_hold_min=3); assert r["entry"] == 102 and r["reason"] == "time", r
# 6 costs: only 10 minutes of history -> 24h qv < 0.5M -> 0.5 % per side; stop pays double
n, s = sim.net(dict(entry=100, exit=96, entry_min=1002, reason="stop"), "GAP"); assert abs(s - 0.005) < 1e-12 and n < -0.05, (n, s)   # no 24h history yet -> most conservative tier
# 7 account: notional below 5 USDT skipped; risk budget enforced
a = sim.account([dict(sym="X", entry_min=1, exit_min=2, entry=1.0, stop_pct=0.04, r=-0.5),
                 dict(sym="X", entry_min=3, exit_min=4, entry=1.0, stop_pct=0.04, r=0.1),
                 dict(sym="X", entry_min=5, exit_min=6, entry=1.0, stop_pct=0.10, r=0.1)], start=7.0)
assert a["trades"] == 1 and a["skipped"]["notional"] == 2, a   # balance 3.5 after the loss -> later trades below 5 USDT
a = sim.account([dict(sym="X", entry_min=5, exit_min=6, entry=1.0, stop_pct=0.10, r=0.1)], start=7.0); assert a["skipped"]["risk"] == 1, a
print("all 7 tests passed")
