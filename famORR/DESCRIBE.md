# ORR closed test: how the trades ended (descriptive; no verdict, no N)

Reproduces RESULT.json: n 995 vs 995, mean R +0.0181 vs +0.0181.

| ending | trades | share | average R | total R |
|---|---|---|---|---|
| target | 308 | 31% | +1.114 | +343.3 |
| stop | 299 | 30% | -1.008 | -301.3 |
| breakeven stop | 363 | 36% | -0.093 | -33.8 |
| time | 25 | 3% | +0.395 | +9.9 |
| **all** | 995 | 100% | +0.018 | +18.0 |

Average winning trade +1.081 R (328 trades), average losing trade -0.504 R (667 trades), payoff ratio 2.14.
Average real risk per trade 0.318% of price (the stop sits 0.219% below the range low, entry is higher). Average round-trip spread cost 0.014 R.
For reference, a full target is +2R only if the entry is at the range low; the average target hit here paid the 'target' row above.

## Break-even stops: where the loss comes from

| trades | average R | spread part (R) | gap-through part (R) | share that gapped through the stop | gap part when it gapped (R) | share with R > -0.02 |
|---|---|---|---|---|---|---|
| 363 | -0.093 | -0.014 | -0.079 | 31% | -0.260 | 64% |

If the stop had filled exactly at the entry price (no gap), each of these trades would have lost only its spread part. Total R if gaps were removed: -5.0 vs -33.8 actual.
