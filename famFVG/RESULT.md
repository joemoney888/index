# FVG retest, three gap-size variants: result (run once)

Spec: docs/FVG_REGISTRATION.md (N 941,569). OOS 2021-05-20 to 2024-12-31 decides; replication 2025-01-02 to 2026-11-17 is descriptive. Data sha256 bec75a837021de98...

**All three variants CLOSED: none met the frozen rule**

| variant | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |
|---|---|---|---|---|---|---|---|---|---|---|
| V025 | 697 | +0.055 | 1.62 | 53/2/46 | 1.13 | +0.038 | +0.079 | +0.139 | +0.08/+0.01/+0.07 | False |
| V050 | 517 | +0.062 | 1.57 | 53/2/45 | 1.15 | +0.047 | +0.108 | +0.180 | +0.12/+0.01/+0.06 | False |
| V100 | 193 | -0.010 | -0.16 | 48/3/49 | 0.98 | -0.020 | +0.151 | +0.255 | +0.04/-0.07/-0.01 | False |

## Replication 2025-26 (descriptive), long/short split, signals

- V025: replication 333 trades mean +0.010 R; OOS long 368 (+0.099 R), short 329 (+0.006 R); signals OOS/rep {'oos': 1165, 'rep': 555}, unfilled {'oos': 468, 'rep': 222}
- V050: replication 218 trades mean -0.033 R; OOS long 269 (+0.101 R), short 248 (+0.018 R); signals OOS/rep {'oos': 867, 'rep': 391}, unfilled {'oos': 350, 'rep': 173}
- V100: replication 72 trades mean +0.132 R; OOS long 89 (+0.051 R), short 104 (-0.061 R); signals OOS/rep {'oos': 339, 'rep': 130}, unfilled {'oos': 146, 'rep': 58}

## Year by year, mean R (n)

| variant | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| V025 | +0.039 (117) | +0.088 (195) | +0.025 (184) | +0.061 (201) | +0.062 (170) | -0.045 (163) |
| V050 | +0.112 (85) | +0.059 (155) | +0.046 (134) | +0.049 (143) | +0.011 (112) | -0.079 (106) |
| V100 | +0.074 (29) | +0.005 (58) | -0.094 (52) | +0.011 (54) | +0.220 (35) | +0.049 (37) |

## Decision rules
- V025: a_t_ge_2.8=False, b_mean_ge_0.05R=True, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False
- V050: a_t_ge_2.8=False, b_mean_ge_0.05R=True, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False
- V100: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=False, d_spread_x2_positive=False, e_above_null_p975=False
