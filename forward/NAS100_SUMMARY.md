# US index forward shadow (the NAS100 rule, unchanged, on NAS100, SPX500 and US30)

Forward period starts 2026-11-19. Paper replay of the exact tested rule; no orders. Backtest expectation per trade: NAS100 +0.03 to +0.07R, SPX500 and US30 about +0.015R.

| Market | Trades | Avg R | Cumulative R | Win rate | t-stat |
|---|---|---|---|---|---|
| NAS100 | 33 | -0.072 | -2.4 | 48% | -0.66 |
| SPX500 | 44 | +0.051 | +2.2 | 43% | 0.56 |
| US30 | 48 | -0.014 | -0.7 | 52% | -0.18 |

Pooled: 125 trades, -0.007R average, t -0.13. Data to 2026-11-30 23:00 UTC.
- Verdict: TOO EARLY until about 300 trades per market (about 2 months); then it counts only if the average stays positive with t >= 2.


_The no-target variant (kt 20) was switched off on 2026-11-21; its earlier rows are kept in forward/*_open_shadow.csv and count for nothing._