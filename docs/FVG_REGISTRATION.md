# Registration: Fair Value Gap (FVG) retest on NAS100, three gap-size variants

Status: REGISTERED, NOT RUN (5 Dec 2026). Written before any FVG result is computed on our data. Demo and research only; nothing here is advice to trade real money.
Source: FTMO blog "Boost Your Trading Edge with the Fair Value Gap Strategy" (printout 5 Dec 2026). It is a marketing article: no results, no sample, no costs. Only the mechanical rules are used. Idea card: bot-contest `research/ideas/ftmo_fair_value_gap.md`.
Prior that any variant passes: about 3%. A limit entry at the edge of an impulse is a pullback entry; our closed ORR, Ranch (pre-2025) and ORB tests were flat once drift was removed.
N cost: +3 (one per gap-size variant). Last recorded N: 941,566. Ledger entry pre-created: **941,569**. Luck bar sqrt(2 ln 941,569) + 0.5 = 5.75.
Overlap declaration: same market and data as famA/famB/famORR/famRANCH; signals are intraday impulses so some days overlap with ORB breakouts. Variants are nested (gap >= 1.0 ATR is a subset of >= 0.5 ATR), so results are strongly correlated.

## Frozen conventions
- Data: the pinned NAS100 5-minute file (OANDA mid OHLC plus spread), aggregated to 15-minute bars (bars named by opening time, America/New_York). Regular session only: bars opening 09:30 to 15:45. All three bars of a gap must be in the same session day (no overnight gaps, as the article says).
- Sample for the PASS decision (OOS): 2021-05-20 to 2024-12-31. Descriptive replication: 2025-01-02 to 2026-11-17. Same calendar and holiday exclusions as famRANCH.
- Both sides traded, one trade per day per variant (the first filled).
- ATR = Wilder 14-period ATR of 15-minute true range, computed on the continuous series, value at the close of the gap-completing bar (no look-ahead).
- Costs, fills and tie rules as in RANCH_OOS_REGISTRATION: pay the entry half-spread, give up the exit half-spread, a bar touching stop and target is a stop, a bar opening beyond the stop fills at that open.
- R = net P&L / (entry price minus initial stop price) after costs.

## Rule
Bars i-2, i-1 (the gap candle) and i, all in the session.
- Long FVG: low[i] > high[i-2]. Gap = [high[i-2], low[i]]. Size = low[i] - high[i-2].
- Short FVG: high[i] < low[i-2]. Gap = [high[i], low[i-2]]. Size = low[i-2] - high[i].
- Variants: minimum gap size 0.25, 0.50 and 1.00 x ATR (V025, V050, V100).
- Entry: a limit order at the nearest edge of the gap (long: low[i]; short: high[i]), placed at the close of bar i, valid for the next 4 bars (i+1 to i+4), cancelled after that or at 15:45. Fills when price trades through the level (long: low <= level; short: high >= level); fill at the level, or at the bar open if it opens beyond the level in our favour, plus half-spread against us.
- Stop: long at low[i-1]; short at high[i-1]. Skip if the stop is not beyond the entry.
- Target: 1.0 R fixed. (The article's first target distance is not in the printed text; 1R is chosen here before any run and is not varied.)
- No break-even, no trailing stop (the article's trailing-to-the-last-FVG rule is ambiguous and is dropped; stated so no one claims it was tested).
- Exit: any open position at the open of the 15:45 bar.
- If a new signal appears while a trade or order is open, it is ignored.

## Decision rule (frozen, applied to the OOS sample only, per variant)
PASS only if ALL hold: (a) pooled one-sided t >= 2.8 with Newey-West 5 lags; (b) mean net R >= +0.05; (c) at least 2 of 3 equal-count thirds positive; (d) mean still > 0 with the spread doubled; (e) mean above the 97.5th percentile of a random-entry null (1,000 runs: same days and sides, same stop distance in percent of entry, 1R target, entry at the open of a random 15-minute bar in the session window 09:45-15:30).
Anything else: CLOSED in writing. A pass is "passed its frozen rule, not established" unless it also beats the luck bar, and is never promoted without a separate PM ruling.

## Reporting (descriptive)
Trades, share of days with a signal, win/BE/loss %, average R, profit factor, max drawdown in R, thirds, long vs short split, year-by-year mean R, the 2025-26 replication, and the number of unfilled setups.

## Clarification made before any real-data run (no number changes)
On the bar where a limit order fills, only the stop is checked and the target cannot be credited (the bar's high may have come before the fill); from the next bar on, stop before target. Found when the runner showed a positive mean on zero-drift synthetic data (an optimistic same-bar target credit); fixed before the real run. The random-entry null enters at a bar open, so it uses the ordinary rule.
Second clarification (same date, before any real run): signals use the 15-minute bars as written, but order fills and trade management (stop, target, time exit) run on the underlying 5-minute bars, so a 15-minute bar's unknown intrabar order does not decide a trade; the limit order is live from the close of bar i to the end of bar i+4 (never past the 15:45 exit). The null's candidate entry bars are 5-minute bars opening 09:45-15:30. Residual conservatism (target not credited on the 5-minute fill bar) showed as about -0.04R on zero-drift synthetic data before costs; it is frozen as is.

## Runner
To be written as `famFVG/run.py` with tests and a workflow `fvg.yml`, smoke-tested on synthetic random-walk data only. This registration freezes the rules; the runner may not change them.
