# TEAMB-05 — Intraday cross-sectional session momentum (time-of-day) (pre-registered)
**Idea.** Intraday momentum: the coin leading the Asia+Europe session attracts US-session attention/flow
(retail top-gainer lists, social media) and continues into the US afternoon.

**Rules.** Signal once per day at E UTC (bar close). Candidates: eligible, qv24 >= 5 M, listing age >= 7 d.
rs = close(E)/open(00:00 UTC same day) − 1. Pick the coin with the highest rs; trade only if rs >= M and
the last hourly bar before E closed green. Exit: stop 5 %, no TP, time exit at 21:00 UTC
(max_hold = (21 − E) h).

**Grid (4).** M ∈ {0.05, 0.10} × E ∈ {12:00, 14:00}.
**Selection.** Common rule.
