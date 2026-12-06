# Registration: 15-minute opening-range breakout on a 5-minute chart, with a measured (tick-volume) VWAP filter, NAS100

Status: REGISTERED, NOT RUN (6 Dec 2026). Written before any VWAP-filtered result exists on our data. Demo and research only; nothing here is advice to trade real money.
Source: the Ami/FTMO research handoff (FTMO "Opening Range Breakout Strategy: How to Master the 15:30 US Session" and the VWAP variants set out in the handoff). No claim from those sources is taken as evidence; only the mechanical rules are used.
Prior that any filter variant passes: about 3%. The plain breakout has already been tested here without a filter and was flat out of sample (OG 15m control in the Ranch test: win/BE/loss 38/28/34, mean about +0.04 to +0.06R before the drift check; famORR and famB closed). The question here is only whether a measured VWAP condition adds value over the plain breakout.
N cost: +5 (V1 to V5). V0 (plain breakout, same entry and exit) is the control and spends no N. Last recorded N: 941,570. Ledger entry pre-created: **941,575**. Luck bar sqrt(2 ln 941,575) + 0.5 = 5.75.
Overlap declaration: same market, data, opening-range family and days as famB ORB, famORR and famRANCH; V1 to V5 are nested filters on the same V0 breakouts, so their results are strongly correlated.

## Data and what "volume" means
NAS100 (OANDA, 5-minute mid candles, 2021-05-19 to 2026-11-18, produced by `research_fetch_vol.py`: t, o, h, l, c, spread, volume). The volume is OANDA's TICK COUNT per candle, not traded volume. Every VWAP below is therefore a TICK-VOLUME-WEIGHTED VWAP, not an exchange-volume VWAP. Times are America/New_York (daylight saving handled by the zone, never a fixed UTC hour). Bars are named by their opening time. Sample for the PASS decision (OOS): 2021-05-20 to 2024-12-31; replication (descriptive): 2025-01-02 to 2026-11-17. Same calendar, holiday and 78-bar eligibility rules as famRANCH. Costs and tie rules as in RANCH_OOS_REGISTRATION (entry pays half the spread, exit gives up half; stop checked before target in a bar; a bar opening beyond the stop fills at that open; no financing).

## Common rules (all variants)
- Opening range: high RH and low RL of the three completed M5 bars opening 09:30, 09:35, 09:40 (needs all three).
- Trigger bars: M5 bars opening 09:45 to 10:55. Long trigger: the bar CLOSES above RH. Short trigger: the bar CLOSES below RL. Entry = next bar's open (at or before 11:00). One trade per day. If a variant's filter fails on a trigger, scanning continues with later bars up to 10:55.
- Stop: the opposite side of the opening range (long: RL, short: RH). Target: 1.0 R from the fill (R = fill minus stop). Time exit at the open of the 15:55 bar. No break-even, no trailing, no ATR stop (these alternatives from the handoff are NOT tested here: one exit rule only, to limit the number of comparisons).
- Both directions traded; shorts simulated on mirrored prices.
- ATR = Wilder 14-period ATR of M5 true range on the continuous series, value at the close of the trigger bar.
- VWAP_j = sum over bars 09:30..j of (TP x volume) / sum of volume, TP = (H+L+C)/3, anchored at 09:30 each day, using completed bars only. If cumulative volume is 0 the VWAP is undefined and the filter fails.

## Variants (thresholds frozen here, none tuned)
- V0 control: no VWAP condition.
- V1 VWAP direction: long if VWAP_k > VWAP_(k-3) (rising over the preceding 15 minutes), short if VWAP_k < VWAP_(k-3); k is the trigger bar.
- V2 normalised slope: s_k = least-squares slope of VWAP_(k-3..k) (four observations, price points per 5-minute bar); z_k = s_k / ATR_k. Long needs z_k >= +0.05, short needs z_k <= -0.05.
- V3 slope and curvature: V2's slope condition AND curvature c_k = (s_k - s_(k-1)) / ATR_k with s_(k-1) the slope over VWAP_(k-4..k-1); long needs c_k >= 0, short needs c_k <= 0 (the slope is not fading). Undefined for the earliest trigger bars, which then fail.
- V4 slope plus two closes: V2's condition AND the closes of bars k and k-1 both on the trade side of their own VWAP (long: above, short: below).
- V5 distance restriction: no direction filter; trade the first trigger where |close_k - VWAP_k| <= 1.0 x ATR_k (do not chase an extended breakout).

## Decision rule (frozen, OOS sample only, for V1 to V5; V0 is reported, not decided)
PASS only if ALL hold: (a) pooled one-sided t >= 2.8 with Newey-West 5 lags; (b) mean net R >= +0.05; (c) at least 2 of 3 equal-count thirds positive; (d) mean still > 0 with the spread doubled; (e) mean above the 97.5th percentile of a random-entry null (1,000 runs: same days and sides, same stop distance in percent of entry, 1R target, entry at the open of a random M5 bar opening 09:50-11:00); (f) mean R exceeds V0's mean R by at least 0.05 (the filter must add value over the plain breakout, not merely be profitable).
Anything else: CLOSED in writing. A pass is "passed its frozen rule, not established" unless it also beats the luck bar, and is never promoted without a separate PM ruling.

## Reporting (descriptive)
Per variant: trades, win/BE/loss %, mean R, profit factor, max drawdown R, thirds, long versus short, year-by-year mean R, the 2025-26 replication, the number of breakout days filtered out, and for V1 to V5 the difference in mean R between V0 breakouts that pass the variant's filter and those that fail it (the filter's own contribution, using each day's FIRST trigger only).

## Runner
`famORBV/run.py <5-minute csv.gz with volume>` (deterministic, run once, refuses to re-run), tests `tests/test_orbv.py`, workflow `.github/workflows/orbv.yml` (fetches the data with `research_fetch_vol.py`). Smoke-tested on synthetic data only. This registration freezes the rules; the runner may not change them.
