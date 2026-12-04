# US index forward shadow (the NAS100 rule, unchanged, on NAS100, SPX500 and US30)

Forward period starts 2026-11-19. Paper replay of the exact tested rule; no orders. Backtest expectation per trade: NAS100 +0.03 to +0.07R, SPX500 and US30 about +0.015R.

| Market | Trades | Avg R | Cumulative R | Win rate | t-stat |
|---|---|---|---|---|---|
| NAS100 | 50 | -0.025 | -1.2 | 48% | -0.28 |
| SPX500 | 65 | +0.030 | +1.9 | 45% | 0.42 |
| US30 | 68 | -0.015 | -1.0 | 51% | -0.24 |

Pooled: 183 trades, -0.002R average, t -0.04. Data to 2026-12-04 00:00 UTC.
- Verdict: TOO EARLY until about 300 trades per market (about 2 months); then it counts only if the average stays positive with t >= 2.


_The no-target variant (kt 20) was switched off on 2026-11-21; its earlier rows are kept in forward/*_open_shadow.csv and count for nothing._