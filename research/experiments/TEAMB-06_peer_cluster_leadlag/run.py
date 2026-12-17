import sys, datetime as dt, numpy as np; sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMB-00_common"); import tb
X = {"V1": dict(stop_pct=0.04, max_hold_min=240), "V2": dict(stop_pct=0.05, arm_pct=0.03, trail_pct=0.025, max_hold_min=720)}
GRID = [(P, x) for P in (0.02, 0.04) for x in ("V1", "V2")]
def signals(year, P):
    r1 = tb.ret(1); mm = tb.market_median(r1); R = r1 - mm[:, None]; EL = tb.elig(); Q = tb.qv24()
    out = []; last = {}
    for mo in range(1, 13):
        m0 = int(dt.datetime(year, mo, 1, tzinfo=dt.timezone.utc).timestamp() // 60)
        m1 = int(dt.datetime(year + mo // 12, mo % 12 + 1, 1, tzinfo=dt.timezone.utc).timestamp() // 60)
        k0 = tb.row_of_close(m0); k1 = min(tb.row_of_close(m1), tb.NH)
        W = R[k0 - 720:k0]; v = ~np.isnan(W); ok = v.sum(0) >= 500
        Z = np.where(v, W, 0.0)[:, ok]; Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-12); Cm = Z.T @ Z / len(Z); np.fill_diagonal(Cm, -1)
        idx = np.where(ok)[0]; peers = {}
        for a in range(len(idx)):
            top = np.argsort(-Cm[a])[:5]; top = top[Cm[a, top] >= 0.3]
            if len(top) >= 3: peers[idx[a]] = idx[top]
        if not peers: continue
        js = np.array(list(peers)); pm = np.full((len(js), 5), -1)
        for i, j in enumerate(js): pm[i, :len(peers[j])] = peers[j]
        for k in range(k0, k1):
            Rk = R[k]; pv = np.where(pm >= 0, Rk[np.maximum(pm, 0)], np.nan)
            cnt = (~np.isnan(pv)).sum(1)
            with np.errstate(all="ignore"): move = np.nanmean(pv, 1)
            own = Rk[js]; gap = move - own
            msk = (cnt >= 3) & (move >= P) & ~np.isnan(own) & (own <= P / 4) & EL[k, js] & (Q[k, js] >= 5e6)
            for i in np.argsort(-np.where(msk, gap, -np.inf)):
                if not msk[i]: break
                j = int(js[i])
                if k - last.get(j, -10**9) < 12: continue
                out.append((int(tb.close_min(k)), tb.SYMS[j], float(gap[i]))); last[j] = k; break
    return out
if __name__ == "__main__": tb.main("TEAMB-06", GRID, X, signals, lambda P, x: f"P={P},{x}")
