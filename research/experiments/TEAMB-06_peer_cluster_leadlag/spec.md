# TEAMB-06 — Peer-cluster lead-lag / sector rotation (pre-registered)
**Idea.** Sector narratives (AI, memes, L2, gaming) move together; when a coin's statistical peer group pumps
within an hour and the coin itself has not moved, attention spills over to it within hours.

**Rules.** Peers: at the start of each calendar month, for each coin with >= 500 valid hourly residual returns in the previous
30 days (residual = coin 1h return − market median 1h return), its 5 peers = the 5 coins with the highest correlation
of residuals (must be >= 0.3). Peer move = mean of peers' residual 1h returns in hour k (peers with data only, >= 3).
gap = peer move − own residual 1h return. Candidates: eligible, qv24 >= 5 M, peer move >= P, own residual <= P/4.
Pick the max gap. Per-coin cooldown 12 h.

**Grid (4).** P ∈ {0.02, 0.04} × exit ∈ {V1: stop 4 %, max 4 h ; V2: stop 5 %, arm 3 %, trail 2.5 %, max 12 h}.
**Selection.** Common rule.
