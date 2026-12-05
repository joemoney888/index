# Trading Ranch five-rule out-of-sample test: result (run once)

Spec: docs/RANCH_OOS_REGISTRATION.md (N 941,566). OOS 2021-05-20 to 2024-12-31 decides; replication 2025-01-02 to 2026-11-17 is descriptive. Data sha256 b4eb1897eb97aaa7...

**All five rules CLOSED: none met the frozen rule**

| rule | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |
|---|---|---|---|---|---|---|---|---|---|---|
| pink | 362 | -0.038 | -0.61 | 47/1/52 | 0.93 | -0.050 | -0.116 | -0.036 | -0.07/+0.13/-0.17 | False |
| sunrise | 519 | +0.001 | 0.03 | 46/0/54 | 1.00 | -0.010 | +0.003 | +0.079 | -0.01/+0.03/-0.02 | False |
| golden | 189 | -0.022 | -0.24 | 44/0/56 | 0.96 | -0.033 | -0.001 | +0.128 | -0.10/+0.01/+0.02 | False |
| tokyo | 713 | -0.030 | -0.75 | 40/3/57 | 0.94 | -0.101 | +0.017 | +0.070 | -0.09/-0.04/+0.04 | False |
| greenie | 331 | +0.054 | 1.00 | 48/1/51 | 1.11 | +0.042 | +0.191 | +0.275 | +0.08/-0.11/+0.19 | False |

## Replication window (descriptive) next to the vendor's approximate average trade in R

| rule | trades | mean R (ours) | vendor approx R |
|---|---|---|---|
| pink | 195 | -0.013 | 0.15 |
| sunrise | 282 | +0.131 | 0.23 |
| golden | 116 | +0.281 | 0.41 |
| tokyo | 367 | +0.048 | 0.17 |
| greenie | 165 | +0.135 | 0.2 |

Implementation check: at least one rule is positive in the replication window

## Year by year, mean R (n)

| rule | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| pink | -0.142 (66) | -0.033 (101) | +0.239 (94) | -0.232 (101) | -0.131 (109) | +0.136 (86) |
| sunrise | +0.067 (92) | -0.098 (142) | +0.116 (141) | -0.055 (144) | +0.140 (148) | +0.122 (134) |
| golden | +0.050 (31) | -0.107 (65) | +0.053 (53) | -0.039 (40) | +0.349 (56) | +0.217 (60) |
| tokyo | -0.136 (123) | -0.026 (191) | -0.047 (201) | +0.050 (198) | +0.115 (195) | -0.027 (172) |
| greenie | +0.227 (60) | -0.152 (76) | -0.011 (103) | +0.185 (92) | +0.161 (90) | +0.103 (75) |

## Decision rules by rule

- pink: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=False, d_spread_x2_positive=False, e_above_null_p975=False
- sunrise: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=False, d_spread_x2_positive=False, e_above_null_p975=False
- golden: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=False, e_above_null_p975=False
- tokyo: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=False, d_spread_x2_positive=False, e_above_null_p975=False
- greenie: a_t_ge_2.8=False, b_mean_ge_0.05R=True, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False

## OG 15m ORB control (descriptive, no pass rule)

- both, oos: 898 trades, mean R +0.043, win/BE/loss 38/28/34 %, exits {'target': 322, 'be': 265, 'stop': 273, 'time': 38}
- both, replication: 464 trades, mean R +0.032, win/BE/loss 36/31/33 %, exits {'stop': 132, 'be': 146, 'target': 156, 'time': 30}
- long, oos: 689 trades, mean R +0.048, win/BE/loss 39/29/32 %, exits {'target': 226, 'time': 62, 'be': 205, 'stop': 196}
- long, replication: 351 trades, mean R +0.061, win/BE/loss 39/29/31 %, exits {'stop': 92, 'be': 101, 'time': 43, 'target': 115}

Vendor's published OG split: win 32.4 / break-even 36.7 / loss 30.9 %; the video's claim: 55 / 22 / 22 %.
