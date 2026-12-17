# TEAMB-08 — Relative strength in a weak market (idiosyncratic news continuation) (pre-registered)
**Idea.** A coin rising strongly while the market falls is driven by idiosyncratic information (partnership, listing
elsewhere, buyback). Such information-driven moves are under-reacted to and continue for 1–3 days, in contrast to
pumps in a rising market which are mostly beta.

**Rules.** Signal times: every 4 h bar close. Market median r24 <= −0.02. Candidates: eligible, qv24 >= 5 M, listing age >= 30 d.
Pick the coin with the highest r24; trade only if r24 >= R and r24 <= 0.60 (exclude blow-offs). Per-coin cooldown 72 h.

**Grid (4).** R ∈ {0.05, 0.15} × exit ∈ {Q1: stop 6 %, max 24 h ; Q2: stop 6 %, arm 6 %, trail 6 %, max 72 h}.
**Selection.** Common rule.
