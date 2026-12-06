# ORB 15m on M5 with tick-volume VWAP variants: result (run once)

Spec: docs/ORB_VWAP_REGISTRATION.md (N 941,575). OOS 2021-05-20 to 2024-12-31 decides; replication 2025-01-02 to 2026-11-17 is descriptive. Volume = OANDA tick count. Data sha256 c5a451dd7eb950cd...

**V1 to V5 all CLOSED: none met the frozen rule (V0 is the plain-breakout control)**

| variant | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 | 864 | +0.058 | 2.13 | 53/1/45 | 1.14 | +0.050 | +0.152 | +0.187 | +0.04/+0.07/+0.06 | control |
| V1 | 863 | +0.057 | 2.08 | 53/1/46 | 1.14 | +0.049 | +0.145 | +0.183 | +0.05/+0.06/+0.05 | False |
| V2 | 842 | +0.052 | 1.89 | 53/1/46 | 1.13 | +0.044 | +0.154 | +0.189 | +0.03/+0.06/+0.06 | False |
| V3 | 784 | +0.043 | 1.60 | 53/2/45 | 1.11 | +0.035 | +0.176 | +0.210 | +0.02/+0.04/+0.07 | False |
| V4 | 837 | +0.048 | 1.77 | 53/1/46 | 1.12 | +0.041 | +0.155 | +0.192 | +0.04/+0.06/+0.05 | False |
| V5 | 456 | +0.038 | 0.93 | 53/1/46 | 1.09 | +0.029 | +0.063 | +0.117 | -0.03/+0.04/+0.10 | False |

## Filter contribution: V0 breakouts (OOS) whose first trigger passes vs fails each filter

| variant | pass n | pass mean R | fail n | fail mean R |
|---|---|---|---|---|
| V1 | 812 | +0.052 | 52 | +0.161 |
| V2 | 692 | +0.072 | 172 | +0.005 |
| V3 | 280 | +0.041 | 584 | +0.067 |
| V4 | 650 | +0.078 | 214 | -0.002 |
| V5 | 31 | +0.034 | 833 | +0.059 |

## Replication 2025-26 (descriptive) and long/short split

- V0: replication 449 trades mean +0.068 R; OOS long 442 (+0.091 R), short 422 (+0.024 R)
- V1: replication 449 trades mean +0.083 R; OOS long 440 (+0.084 R), short 423 (+0.028 R)
- V2: replication 438 trades mean +0.099 R; OOS long 432 (+0.076 R), short 410 (+0.027 R)
- V3: replication 405 trades mean +0.063 R; OOS long 394 (+0.067 R), short 390 (+0.018 R)
- V4: replication 436 trades mean +0.096 R; OOS long 432 (+0.072 R), short 405 (+0.024 R)
- V5: replication 270 trades mean +0.012 R; OOS long 226 (+0.076 R), short 230 (+0.001 R)

## Year by year, mean R (n)

| variant | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| V0 | +0.134 (145) | +0.069 (242) | +0.003 (239) | +0.057 (238) | +0.119 (237) | +0.010 (212) |
| V1 | +0.153 (145) | +0.069 (242) | -0.005 (239) | +0.048 (237) | +0.144 (237) | +0.015 (212) |
| V2 | +0.154 (136) | +0.054 (236) | -0.022 (238) | +0.066 (232) | +0.164 (229) | +0.028 (209) |
| V3 | +0.132 (125) | +0.019 (216) | -0.007 (220) | +0.063 (223) | +0.111 (214) | +0.009 (191) |
| V4 | +0.146 (136) | +0.063 (233) | -0.024 (236) | +0.050 (232) | +0.156 (228) | +0.029 (208) |
| V5 | +0.003 (54) | +0.030 (126) | +0.004 (133) | +0.090 (143) | +0.082 (140) | -0.065 (130) |

## Decision rules
- V1: a_t_ge_2.8=False, b_mean_ge_0.05R=True, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_beats_V0_by_0.05R=False
- V2: a_t_ge_2.8=False, b_mean_ge_0.05R=True, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_beats_V0_by_0.05R=False
- V3: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_beats_V0_by_0.05R=False
- V4: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_beats_V0_by_0.05R=False
- V5: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_beats_V0_by_0.05R=False
