# EXP-025 — Classic TA strategies only in a BTC bull regime (pre-registered 2026-12-17 22:30, before computing)
**Hypothesis:** the Team D strategies that were positive in 2023–2024 and negative in 2025–2026 owe their profit to the market regime. If entries are allowed only when BTC's last closed daily close is above its 50-day mean (the EXP-010 rule, which was positive in every year), the losing periods may be cut out.

**Strategies (fixed list, chosen before this test):** UniversalMACD, ReinforcedAverageStrategy, AverageStrategy, GodStra, Low_BB, PatternRecognition, CombinedBinHAndCluc. Their Team D trade logs are reused unchanged; trades are only filtered by the regime at entry.

**Report:** per year 2023 / 2024 / 2025 / 2026 — n, net mean, PF, and the share of entries removed.

**Pass:** net > 0 and PF ≥ 1.1 in each of 2023, 2024, 2025, and net > 0 in 2026.

**Caveat:** these 7 were selected because they were positive in 2023–2024 (Team D results), so 2023–2024 are not independent evidence. 2025 and 2026 are the informative years.
