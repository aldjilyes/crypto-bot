# TEAMC-21 — Wyckoff spring of a sideways 30-day range low
Pre-registered 2026-12-17 before running. Code tc.build_range_spring.
Range at hourly bar t: window [t−720, t−24). L = its lowest low (set >= 72 h ago), Hr = its highest high; sideways if Hr/L − 1 <= 40 %.
Spring at bar t: low < L×0.99 (but >= L×0.94) and close > L (same-bar reclaim). Signal at the close of t.
Stop = sweep low × 0.995 (1.5–8 %). qv24 >= 0.5 M, cooldown 24 h.
Grid (4): target ∈ {range middle (L + 0.5(Hr−L)), range top (L + 0.9(Hr−L))} × hold ∈ {72 h, 168 h}; target must be >= 1.5× stop.
Selection: standard.
