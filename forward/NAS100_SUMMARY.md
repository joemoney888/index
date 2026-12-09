# US index forward shadow (the NAS100 rule, unchanged, on NAS100, SPX500 and US30)

Forward period starts 2026-11-19. Paper replay of the exact tested rule; no orders. Backtest expectation per trade: NAS100 +0.03 to +0.07R, SPX500 and US30 about +0.015R.

| Market | Trades | Avg R | Cumulative R | Win rate | t-stat |
|---|---|---|---|---|---|
| NAS100 | 57 | -0.032 | -1.8 | 49% | -0.38 |
| SPX500 | 76 | +0.042 | +3.2 | 46% | 0.60 |
| US30 | 94 | +0.004 | +0.4 | 50% | 0.07 |

Pooled: 227 trades, +0.008R average, t 0.20. Data to 2026-12-09 23:00 UTC.
- Verdict: TOO EARLY until about 300 trades per market (about 2 months); then it counts only if the average stays positive with t >= 2.


_The no-target variant (kt 20) was switched off on 2026-11-21; its earlier rows are kept in forward/*_open_shadow.csv and count for nothing._