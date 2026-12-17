import sys, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMC-00_common"); import tc
pools = {"4h_reclaim": dict(tf=4, w=3, B=0.05, tol=0.01, LB=1440, rtf=4, rw=3, kind="reclaim"),
         "1d_reclaim": dict(tf=24, w=3, B=0.10, tol=0.01, LB=2160, rtf=24, rw=3, hold_h=168, N=12, kind="reclaim")}
a, b = tc.year_rows(2023)
for name, part in pools.items():
    cfg = dict(tc.DEF, **part); sigs = [s for s in tc.build_support(cfg) if a <= s["row"] < b]
    S = tc.select(sigs, cfg); T = tc.simulate(S)
    F = {(s["sym"], int(tc.close_min(s["row"]))): s for s in sigs}
    rows = [(F[(t["sym"], t["sig_min"])], t) for t in T]
    print("==", name, len(rows), "gross", np.mean([t["gross"] for _, t in rows]) * 100)
    def bucket(label, fn):
        g = {}
        for f, t in rows:
            g.setdefault(fn(f), []).append((t["gross"], t["r"]))
        print(" ", label, {k: (len(v), round(np.mean([x[0] for x in v]) * 100, 2), round(np.mean([x[1] for x in v]) * 100, 2)) for k, v in sorted(g.items(), key=lambda kv: str(kv[0]))})
    bucket("trend1200>0", lambda f: f["tr1200"] > 0); bucket("trend480>0", lambda f: f["tr480"] > 0)
    bucket("btc_up30", lambda f: f["btc_up"]); bucket("btc72>0", lambda f: f["btc72"] > 0)
    bucket("vspike", lambda f: "nan" if np.isnan(f["vsp"]) else "<1" if f["vsp"] < 1 else "1-2" if f["vsp"] < 2 else "2-4" if f["vsp"] < 4 else ">4")
    bucket("wick", lambda f: "<.3" if f["wick"] < .3 else ".3-.6" if f["wick"] < .6 else ">.6")
    bucket("d7", lambda f: "<-25%" if f["d7"] < -.25 else "-25..-15" if f["d7"] < -.15 else "-15..-8" if f["d7"] < -.08 else ">-8%")
    bucket("qv24", lambda f: "<2M" if f["qv24"] < 2e6 else "2-10M" if f["qv24"] < 1e7 else "10-50M" if f["qv24"] < 5e7 else ">50M")
    bucket("hour6", lambda f: f["hour"] // 6)
    bucket("K", lambda f: min(f["K"], 3)); bucket("RR", lambda f: min(f["RR"], 2))
    bucket("stop", lambda f: "<3%" if f["stop_pct"] < .03 else "3-5%" if f["stop_pct"] < .05 else ">5%")
    bucket("r24", lambda f: "<-10%" if f["r24"] < -.1 else "-10..-3" if f["r24"] < -.03 else "-3..3" if f["r24"] < .03 else ">3%")
