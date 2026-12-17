# EXP-014 — Peer-cluster lead-lag, strict threshold (pre-registered 2026-12-17 09:00, one fixed configuration)
Source: TEAMB-06 (independent team). It is the only idea that was positive before costs in two years.

**Configuration:** TEAMB-06 rules exactly as in its spec, with P = 4 % and exit V1 (stop 4 %, max 4 h). Same code (`TEAMB-06_peer_cluster_leadlag/run.py`, grid index 2).

**Contamination:** this configuration was seen on 2023 (n 48, net +2.06 %, CI [−0.44, 6.05]), so 2023 is not evidence. It has **not** been run on 2024, 2025 or 2026.

**Plan:**
- Run 2024 and 2025 unchanged.
- If both have a mean net > 0, freeze the configuration and run the 2026 holdout once.

**Known gate failure:** the expected n of about 50 per year is below the 100/year frequency gate (C3). This is reported, not waived.
