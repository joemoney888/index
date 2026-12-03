# US index forward shadow (the NAS100 rule, unchanged, on NAS100, SPX500 and US30)

Forward period starts 2026-11-19. Paper replay of the exact tested rule; no orders. Backtest expectation per trade: NAS100 +0.03 to +0.07R, SPX500 and US30 about +0.015R.

| Market | Trades | Avg R | Cumulative R | Win rate | t-stat |
|---|---|---|---|---|---|
| NAS100 | 46 | -0.060 | -2.8 | 46% | -0.67 |
| SPX500 | 64 | +0.010 | +0.6 | 44% | 0.15 |
| US30 | 68 | -0.015 | -1.0 | 51% | -0.24 |

Pooled: 178 trades, -0.017R average, t -0.43. Data to 2026-12-03 00:00 UTC.
- Verdict: TOO EARLY until about 300 trades per market (about 2 months); then it counts only if the average stays positive with t >= 2.


_The no-target variant (kt 20) was switched off on 2026-11-21; its earlier rows are kept in forward/*_open_shadow.csv and count for nothing._