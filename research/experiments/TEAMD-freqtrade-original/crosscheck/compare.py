"""Compare run.py simulator trades with freqtrade's own Backtesting output (ft_<strat>.csv)."""
import sys, logging
sys.path.insert(0, "/home/claude/crypto-bot/research/experiments/TEAMD-freqtrade-original")
import pandas as pd, numpy as np
import run as R
strat, pairs, a, b = sys.argv[1], sys.argv[2].split(","), sys.argv[3], sys.argv[4]
logging.disable(logging.CRITICAL)
s = R.load_strategy(strat); P = R.Params(s); rows = []
for p in pairs:
    an = s.ft_advise_signals(s.advise_indicators(R.load_tf(p, s.timeframe), {"pair": p}), {"pair": p})
    rows += R.sim_pair(P, s, p, an)
m = pd.DataFrame(rows, columns=["pair", "entry_min", "exit_min", "entry", "exit", "reason"])
m["open_date"] = pd.to_datetime(m.entry_min * 60, unit="s", utc=True)
m = m[(m.open_date >= a) & (m.open_date < b)]
f = pd.read_csv(f"/home/claude/crypto-bot/research/experiments/TEAMD-freqtrade-original/crosscheck/ft_{strat}.csv", parse_dates=["open_date", "close_date"])
j = m.merge(f, on=["pair", "open_date"], how="outer", indicator=True)
both = j[j._merge == "both"]
print(f"{strat}: ours={len(m)} freqtrade={len(f)} matched_entries={len(both)} only_ours={(j._merge=='left_only').sum()} only_ft={(j._merge=='right_only').sum()}")
same_exit = (pd.to_datetime(both.exit_min * 60, unit="s", utc=True) == both.close_date)
px = np.isclose(both.exit, both.close_rate, rtol=1e-6)
print(f"  same exit candle {same_exit.sum()}/{len(both)}, same exit price {px.sum()}/{len(both)}")
g = lambda e, x: (x / e - 1).mean() * 100
print(f"  gross mean ours {g(m.entry, m.exit):.3f}%  freqtrade {g(f.open_rate, f.close_rate):.3f}%")
d = both[~(same_exit & px)]
if len(d): print(d[["pair", "open_date", "reason", "exit_reason", "exit", "close_rate", "close_date"]].head(8).to_string())
