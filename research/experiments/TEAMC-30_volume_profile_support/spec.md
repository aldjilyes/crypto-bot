# TEAMC-30 — Volume-profile supports (high-volume nodes of the last 30 days)
Pre-registered 2026-12-17 before running. Code tc.build_vprofile (hourly panel).
At each UTC day start: profile of the previous 720 h (hourly quote volume by typical price, 1 % log bins, 3-bin smoothing).
HVN = local maximum with volume >= 1.5 × mean bin volume. Support = highest HVN at least 3 % below the day open (B=0.03).
Test = first hourly bar of that day with low <= node×1.005. touch: green close above node, low >= node×0.99. reclaim: low < node×0.99
(>= node×0.94) and close > node. Target = next HVN above close×1.005, ×0.995, >= 2 × stop. Stop = min(node, test low)×0.995, 1.5–8 %.
Hold 72 h, qv24 >= 0.5 M, cooldown 24 h.
Grid (4): kind ∈ {touch, reclaim} × BTC regime filter ∈ {none, BTC > 720 h SMA}. Selection: standard.
