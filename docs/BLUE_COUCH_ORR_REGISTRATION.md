# Registration: opening-range dip-and-reclaim, long only ("Blue Couch 5m ORR" replication), NAS100

Status: REGISTERED, NOT RUN (5 Dec 2026). Written before any result was computed. Demo and research only; nothing here is advice to trade real money.
Source: The Trading Ranch strategy page "Blue Couch 5m ORR" (checked 5 Dec 2026). The page's own figures are a hypothetical backtest (1 Jan 2025 to 4 Dec 2026, NQ futures, 1 Micro, 411 trades, +$7,522, win 33.3% / break-even 21.7% / loss 45.0%, profit factor 1.33) combined with an unstated number of forward trades, with "estimated" costs and the full trade log behind a paid tier. Those claims add nothing to the prior. Only the mechanical rule is used.
Prior that it passes: about 5-8%. Reason: it is a near relative of the closed ORB (t 2.45), its three numbers (target 120, stop 60, break-even 60 points) look tuned on one window, and its own implied t is about 2.3 (reviewer's arithmetic: 411 trades, average +0.15R, per-trade SD about 1.3R).
N cost: +1 (one primary spec). The entry in the ledger is created BEFORE the run. Last recorded N: 941,559 (29 Nov); read the current figure from the ledger.
Overlap declaration: same market, same opening-range family and the same days as the closed ORB (famB) and the unrun fade in Idea 1. The result is correlated with those, not independent.

## Frozen rule (all times America/New_York; bars are named by their OPENING time, as in FAMILY_A_SPEC)
1. Range = high (RH) and low (RL) of the 5-minute bar opening 09:30. No trade that day if the bar is missing.
2. Dip: after 09:35, the first 5-minute bar whose LOW is below RL.
3. Reclaim: starting with the dip bar itself, the first bar whose CLOSE is above RL. Entry = LONG at the OPEN of the next bar (market, adverse half-spread, as the other specs). If the bar after the reclaim opens at or above the target, or at or below the stop, skip the day. One trade per day; no short side.
4. Last entry: the entry bar must open at or before 15:45. Exit by time: market at the open of the 15:55 bar (12:55 on the early-close days listed in famA/calendar.json).
5. Distances are frozen as a PERCENT of RL, because the index level is very different across 2021-2026: stop = RL x (1 - 0.00219), target = RL x (1 + 0.00438), break-even trigger = RL x (1 + 0.00219). These are the page's 60 / 120 / 60 points divided by its example range low of 27,378.75. A secondary, informational-only run uses the page's fixed 60 / 120 / 60 points; it is not a second spec and adds nothing to a pass.
6. Break-even: once a bar's HIGH reaches the trigger, the stop moves to the entry price from the NEXT bar. Inside one bar the stop is assumed hit before the target; a bar open beyond the stop fills at that open (gap-aware, as in the other specs). The target fills at the target price.
7. R = net P&L / (entry price minus initial stop price), after each bar's own half-spread at entry and exit. No commission on index CFDs (to be verified at run time, as in other specs). No financing (intraday).
8. Days: the same frozen sample as Family A (start 2021-05-20, end 2026-11-17), excluding full-holiday AND early-close days per famA/calendar.json (clarified before any run: the 12:55 exit in item 4 is therefore unused), and days with fewer than 78 bars from 09:30 to 16:00.

## Decision rule (frozen)
PASS only if ALL hold: (a) pooled one-sided t >= 2.8 with Newey-West 5 lags; (b) mean net R >= +0.05; (c) at least 2 of the 3 Family A thirds positive; (d) mean still > 0 with the spread doubled; (e) mean above the 97.5th percentile of a random-entry null (1,000 runs: same days, same stop and target, entry at the open of a random 5-minute bar between 09:35 and 15:45); (f) the long-only drift control: mean net R on the same days must exceed the mean R of the null in (e), which is reported with the result.
Anything else: CLOSED in writing. A pass is recorded as "passed its frozen rule, not established" unless it also beats the cumulative-N luck bar used elsewhere in this project, and is never promoted to a scored bot without a separate PM ruling.
No tuning of any number above after seeing any result. Variants (short side, other range length, other target) are new registrations.

## Reporting (descriptive, not decisive)
Trades, win %, break-even %, loss %, average R, profit factor, max drawdown in R, % of days at or above 0R, Monday to Friday split, per-third table, share of days with no dip or no reclaim, and the informational fixed-points run.

## Runner
`famORR/run.py <NAS100 5-minute csv.gz: t,o,h,l,c,spread>` (deterministic, run once, writes RESULT.json and RESULT.md, refuses to re-run) with unit tests in `tests/test_orr.py`. Run it from GitHub: Actions > orr > Run workflow (it rebuilds the pinned 5-minute NAS100 data from OANDA with the repo's existing secrets). Written and smoke-tested on synthetic random-walk data only (no real result seen). Before pressing Run, add the +1 entry to the N ledger.
