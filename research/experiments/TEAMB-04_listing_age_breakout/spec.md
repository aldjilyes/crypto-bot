# TEAMB-04 — Post-listing first reclaim (listing-age effect) (pre-registered)
**Idea.** New Binance listings typically sell off for days/weeks (airdrop/unlock supply, market makers distributing).
Once the seller overhang is largely absorbed (deep drawdown from the post-listing high), the first strong
reclaim of the previous day's high on rising volume can start a fast squeeze in a still-hyped, thinly floated coin.

**Rules (UTC daily bars built from the hourly panel, complete days only).**
Listing age at signal between 3 and 60 days. Let ATH = max daily high since listing (incl. listing day) up to the day before.
1. close(d) <= (1 − DD) × ATH  (deep drawdown)
2. close(d) > high(d−1)
3. qv(d) >= qv(d−1), qv(d) >= 2 M
4. eligible; per-coin cooldown 5 days. Same-day multiple → largest qv(d)/qv(d−1).
Signal time = 00:00 UTC of the next day (daily close).

**Grid (4).** DD ∈ {0.30, 0.50} × exit ∈ {W1: stop 6 %, TP 12 %, max 72 h ; W2: stop 6 %, arm 6 %, trail 6 %, max 72 h}.
**Selection.** Common rule. (n may fall short of 100 — recorded as a failure on count if so.)
