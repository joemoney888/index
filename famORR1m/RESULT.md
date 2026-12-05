# ORR-1m result (run once)

Spec: docs/ORR_1MIN_REGISTRATION.md. Window 2023-11-20 to 2026-11-17, 743 eligible days, 548 trades, data sha256 3b0d6213b8e77f67...

**CLOSED: did not meet the frozen rule**

| management | mean R | win/BE/loss % | PF | max DD (R) |
|---|---|---|---|---|
| 1-minute (this test) | +0.019 | 29/34/37 | 1.06 | 22.9 |
| 5-minute (famORR rule, same trades) | +0.011 | 32/27/41 | 1.03 | 23.4 |

NW t 0.48 | spread x2 mean +0.004 R | null mean -0.025, null 97.5th +0.040 (500 runs)

Rules: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_above_null_mean=True

Thirds: T1 n=187 mean -0.076 R, T2 n=184 mean +0.033 R, T3 n=177 mean +0.104 R

Weekday mean R (0=Mon): 0 +0.113, 1 +0.093, 2 -0.064, 3 +0.012, 4 -0.050
