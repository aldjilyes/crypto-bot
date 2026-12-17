# TEAMC-27 — Time-of-day: support reclaims signalled during 06:00–18:00 UTC only (European/US session liquidity)
Pre-registered 2026-12-17 before running (D1 diagnostic hinted at 06–12 UTC; in-sample flavour on 2023).
Signals: TEAMC-02 4h reclaim / touch, TEAMC-03 daily reclaim / confirm (their own targets/stops/holds), kept only if the signal bar closes in [06:00, 18:00) UTC.
Grid (4): {4h touch, 4h reclaim, daily reclaim, daily confirm}. Selection: standard.
