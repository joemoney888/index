# Opening-range dip-and-reclaim: result (run once)

Spec: docs/BLUE_COUCH_ORR_REGISTRATION.md. Window 2021-05-20 to 2026-11-17, 1368 eligible days, data sha256 f7c617d928558afc...

**CLOSED: did not meet the frozen rule**

| trades | mean R | NW t | win/BE/loss % | PF | max DD (R) | spread x2 mean R | null mean | null 97.5th |
|---|---|---|---|---|---|---|---|---|
| 995 | +0.018 | 0.66 | 33/27/41 | 1.05 | 28.1 | +0.004 | -0.024 | +0.021 |

Rules: a_t_ge_2.8=False, b_mean_ge_0.05R=False, c_two_of_three_thirds_positive=True, d_spread_x2_positive=True, e_above_null_p975=False, f_above_null_mean=True

Thirds: T1 n=333 mean +0.029 R, T2 n=338 mean -0.041 R, T3 n=324 mean +0.068 R

Weekday mean R (0=Mon): 0 +0.084, 1 +0.039, 2 +0.020, 3 -0.042, 4 -0.006

Informational, page's fixed 60/120/60 points: {"n": 1010, "mean_r": 0.04763367843812603, "win_pct": 0.3336633663366337, "be_pct": 0.26633663366336635, "loss_pct": 0.4, "profit_factor": 1.1370702834888862, "max_dd_r": 14.010159016216646}
