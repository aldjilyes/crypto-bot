# TEAMB-03 — Taker-flow flip after a sell-off (order-flow exhaustion) (pre-registered)
**Idea.** During a sell-off aggressive (taker) flow is sell-dominated. When aggressors flip to buy-dominated on high
volume and the bar closes green, sellers are exhausted and a short relief move follows.

**Rules (hourly, per coin).** Let tb = tbq/qv per hour.
1. r6 = close(k)/close(k−6) − 1 <= −D
2. aggregated tb over rows k−3..k−1 <= 0.45
3. tb(k) >= 0.58 and close(k) > open(k)
4. qv(k) >= 1.5 × mean qv of rows k−24..k−1
5. qv24 >= 2 M, eligible. Per-coin cooldown 24 h. When several coins fire in the same hour, take the largest qv(k)/mean ratio.

**Grid (4).** D ∈ {0.06, 0.12} × exit ∈ {Z1: stop 5 %, TP 5 %, max 12 h ; Z2: stop 5 %, arm 3 %, trail 2.5 %, max 24 h}.
**Selection.** Common rule.
