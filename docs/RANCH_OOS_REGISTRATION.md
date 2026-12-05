# Registration: out-of-sample test of five Trading Ranch NQ opening-range rules, on NAS100 data BEFORE their published window

Status: REGISTERED, NOT RUN (5 Dec 2026). Written before any result of any of these rules is computed on our data. Demo and research only; nothing here is advice to trade real money.
Source: five public strategy pages on thetradingranch.com (printouts supplied 5 Dec 2026): Pink Piggie 30m ORR, Sunrise 90m Pre-ORR (and its "Golden Sunrise" filter), Tokyo ORB 15m 1st Breakout, NY 30m ORB Double Greenie, and OG 15m ORB (used only as a descriptive control). Their figures are a hypothetical backtest from 2 Jan 2025 to early Dec 2026 on NQ futures (1 Micro, "estimated" costs), combined with an unstated number of forward trades, with full trade logs behind a paid tier. Those claims add nothing to the prior; only the mechanical rules are used.
Why out of sample: the vendor's window starts 2 Jan 2025, so any rule fitted to it has not seen 2021-05-20 to 2024-12-31. Our NAS100 5-minute data (OANDA mid OHLC plus spread, pinned file used by famA/famB/famORR) covers that period.
Prior that any one passes: about 3-5%. Reasons: all four candidates are long-only buys in a window where the index rose strongly; a plain buy at the open and sell at the close earned about +14 points a day in 2025 (Jan-Sep) but only +1 point a day over 2016-2024 on our other NAS100 file; the vendor's own plain ORB on the same window is flat (343 trades, profit factor 0.99); our closed famORR (the 5-minute relative of Pink Piggie) averaged +0.018R (t 0.66).
N cost: +5 (Pink Piggie, Sunrise, Golden Sunrise, Tokyo, Double Greenie; the OG control and the in-window replication are descriptive and spend no N). Last recorded N: 941,561 (ORR-1m). Ledger entry pre-created: **941,566**. Luck bar sqrt(2 ln 941,566) + 0.5 = 5.75.
Overlap declaration: same market, same opening-range family and the same days as famORR (Pink Piggie is a near relative: same stop and target percentages, 30-minute range, entries only 10:00-11:00, no break-even) and famB ORB. Golden Sunrise is a subset of Sunrise days. Results are correlated, not independent.

## Common frozen conventions (all times America/New_York unless stated; bars are named by their OPENING time)
- Data: NAS100 5-minute bars (t, o, h, l, c, spread), the pinned file produced by research_fetch.py. Prices are OANDA mid. Long only, one trade per day per rule, no short side.
- Sample for the PASS decision (OOS): 2021-05-20 to 2024-12-31. The vendor-window replication (descriptive only, no pass rule): 2025-01-02 to 2026-11-17.
- Days: Monday to Friday; exclude full-holiday and early-close days per famA/calendar.json; require at least 78 bars between 09:30 and 16:00 for the New York rules (Tokyo and pre-market requirements are stated in each rule).
- Costs: a long pays the entry bar's half-spread above the fill and gives up the exit bar's half-spread. No commission on index CFDs (verify at run time) and no financing (no rule crosses the 17:00 rollover).
- Fills: a bar that touches the stop and the target is a stop (adverse order). A bar that opens beyond the stop fills at that open. The target fills at the target price. A stop-order entry fills at max(level, bar open) plus half-spread; on the entry bar the stop is checked against that bar's low after entry (adverse). Time exit at the open of the stated bar.
- Distances are frozen as a PERCENT of the stated level, because the index level differs between 2021 and 2026: the vendor's points divided by the level shown in its example (27,290.50 / 27,046.00 / 27,633.25 / 27,527.00). Fixed-point versions are informational only.
- R = net P&L / (fill price minus the initial stop price), after costs.
- Equal-count thirds of the trades in the OOS sample (by date) are used for the thirds rule.

## Rule 1: Pink Piggie 30m ORR
Range low RL = lowest low of the six 5-minute bars opening 09:30-09:55. Dip: the first bar opening 10:00 or later whose low is below RL. Reclaim: starting with the dip bar, the first bar whose CLOSE is above RL and that opens at or before 10:55. Entry = long at the open of the next bar (must open at or before 11:00, be contiguous, and be below the target and above the stop). Stop = RL x (1 - 0.002199) (60/27,290.5). Target = RL x (1 + 0.004397) (120/27,290.5). No break-even. Exit at the open of the 15:55 bar.

## Rule 2: Sunrise 90m Pre-ORR
RL = lowest low of the 5-minute bars opening 08:00-09:25 (at least 16 of 18 present, else no trade). Dip and reclaim exactly as Rule 1 but from 09:35: dip = first bar opening 09:35 or later with low below RL; reclaim = first bar from the dip bar whose close is above RL and that opens at or before 12:25; entry at the next bar's open (at or before 12:30). Stop = RL x (1 - 0.002773) (75/27,046). Target = RL x (1 + 0.005546) (150/27,046). No break-even. Exit at the open of the 15:55 bar.

## Rule 2b: Golden Sunrise (Rule 2 plus the vendor's filter)
Trade Rule 2 only on days when the 15-minute candle 07:45-08:00 (open of the 07:45 bar, close of the 07:55 bar) closes below BOTH the 72-period and 89-period exponential moving averages of 15-minute closes (alpha = 2/(n+1), seeded with the first close of the continuous 15-minute series, first 200 candles ignored). Same stop, target and exit as Rule 2.

## Rule 3: Tokyo ORB 15m 1st Breakout (Asia/Tokyo clock, so the New York time shifts with US daylight saving)
Range high RH = highest high of the 5-minute bars opening 09:00, 09:05, 09:10 Tokyo time (at least 3 of 3 present). Entry: the first bar opening 09:15 to 12:15 Tokyo time whose HIGH reaches RH; fill at max(RH, bar open) plus half-spread; skip if that fill is at or above the target. Stop = RH x (1 - 0.001628) (45/27,633.25). Target = RH x (1 + 0.003257) (90/27,633.25). No break-even. Exit at the open of the 15:15 Tokyo-time bar. Tokyo weekdays only; require at least 90% of the bars between 09:00 and 15:15 Tokyo time. If the data file lacks Asian-session bars the rule is NOT TESTABLE and is reported as such (the N entry stays spent).

## Rule 4: NY 30m ORB Double Greenie
Filter: the previous regular session closed above its open (close of the 15:55 bar above the open of the 09:30 bar of the previous trading day per the calendar). Range high RH = highest high of the six bars opening 09:30-09:55, range width W = RH - RL. Entry: the first bar opening 10:00 to 14:00 whose HIGH reaches RH; fill at max(RH, bar open) plus half-spread; skip the day if that fill is more than RH + 0.20 x W. Stop = RH x (1 - 0.003270) (90/27,527). Target = RH x (1 + 0.004359) (120/27,527). No break-even. Exit at the open of the 15:55 bar.

## Descriptive control: OG 15m ORB (no pass rule, spends no N)
Range = bars opening 09:30-09:40 (15 minutes). First break of the high (long) or low (short) from 09:45 to 15:45, fill at the level plus half-spread, skipped if price has already run more than 20% of the range past the level. Target = one range beyond the level; stop = the opposite side of the range; stop moves to entry once price is 50% of the way to the target (from the next bar); exit at the 15:55 open. Reported both sides and long only, with win / break-even / loss shares, to compare with the vendor's 32.4 / 36.7 / 30.9% and with the video that claimed 55 / 22 / 22%.

## Decision rule for Rules 1, 2, 2b, 3, 4 (frozen, applied to the OOS sample only)
PASS only if ALL hold: (a) pooled one-sided t >= 2.8 with Newey-West 5 lags; (b) mean net R >= +0.05; (c) at least 2 of 3 equal-count thirds positive; (d) mean still > 0 with the spread doubled; (e) mean above the 97.5th percentile of a random-entry null (1,000 runs: same days, same stop and target distances as a percent of entry, entry at the open of a random 5-minute bar inside that rule's entry window). The null also carries the long-drift control; its mean is reported.
Anything else: CLOSED in writing. A pass is recorded as "passed its frozen rule, not established" unless it also beats the cumulative luck bar of 5.75, and is never promoted to a scored bot without a separate PM ruling. If a rule passes in the OOS sample, a forward shadow log may be started at N +0; no variants.

## Reporting (descriptive, not decisive)
Trades, win %, break-even %, loss %, average R, profit factor, max drawdown in R, per-third table, Monday-Friday split, share of days with no signal, the 2025-01-02 to 2026-11-17 replication per rule next to the vendor's published average trade, and the year-by-year mean R of each rule (a rule that only works in 2025-26 is a drift story, not an edge).
Implementation check (descriptive): if every rule has a mean R <= 0 in the replication window, the report states "vendor result not reproduced by this implementation", and no rule is changed.

## Runner
To be written after the PM's go, as `famRANCH/run.py` with tests in `tests/test_ranch.py` and workflow `.github/workflows/ranch.yml` (run once, refuses to re-run, same pattern as famORR). This registration freezes the rules; the runner may not change them.
