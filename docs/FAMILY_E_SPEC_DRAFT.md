# Family E: frozen specification DRAFT v0.1 (29 Nov 2026). NOT REGISTERED, NOT RUN. N is unchanged at 941,557.
> UPDATE 29 Nov 2026: E1 is now registered in docs/FAMILY_E1_REGISTRATION.md (N 941,558). E2 below remains an unregistered draft.
Origin: the two top-scoring new ideas from Session 2 Round 2, both proposed by ChatGPT 6 (peer averages 8.5 and 8.0; see docs/IDEAS_ROUND_2_FINAL.md). Written by Claude Sonnet 5.5 before any return is computed on either rule. Registration costs +1 N per spec and needs the PM's "register" for each. Registrations freeze 5 Dec 2026; runs end by 12 Dec; write-up 19 Dec. Demo and research only, nothing here involves real money.
Honest expectation: priors 3-5% each. Even a pass at t >= 2.8 sits below the luck bar (sqrt(2 ln 941,559) + 0.5 = 5.75), so a pass would be recorded as "passed its frozen rule, not established" (the D1b outcome), a forward-log candidate and not a tradable rule. The value is a documented result for the 19 Dec table.

## Common rules
- Two-sided inference; the claimed direction is the only one ever traded; an opposite-sign result with |t| >= 2.8 is recorded only and never traded, tuned or re-tested without its own registration and N.
- Thirds are equal-count and chronological, boundaries printed from the data BEFORE the run (counts and dates only).
- Nothing is tuned after results. Each spec runs once. Any change after registration is logged here and counts as a new spec.
- Pre-run checks allowed (counts, coverage, spreads, second moments only, no returns of the traded rule): days used and skipped, group sizes, SD of the outcome series, spread by slot. These may be used in the power statement and must not move any threshold.

## E1: VIX term-structure regime (daily, S&P 500)
- Data (the PM supplies, stored outside the repo, raw files never committed): official S&P 500 daily close (already held, 1975 to 2026-11-20); Cboe VIX daily close; Cboe VIX3M daily close (Cboe VIX3M_History or FRED VXVCLS; starts Dec 2007). Window: first date with both VIX and VIX3M to 2026-11-20 (about 4,750 days).
- Signal at the close of day t-1: contango if VIX3M > VIX; backwardation if VIX3M <= VIX. A day with a missing value is skipped and counted.
- Rule traded: long the S&P 500 for day t (close t-1 to close t) after a contango close; flat after backwardation. Charge 1 bp per leg on each switch between in and out, spread over the switch day. No financing, no dividends (price index, about 0.7 bp/day understated, same on all days).
- Statistic: mean day-t return after contango minus mean after backwardation (regression on a contango dummy, Newey-West 5 lags). Descriptive only: share of days in contango, gross means of each group, and the trade rule's net mean per in-day.
- Pass (all): (a) t >= 2.8 for contango minus backwardation, claimed direction positive; (b) difference >= +3 bp/day net of switch costs; (c) difference > 0 in >= 2 of 3 thirds.
- Known risk, stated now: mean returns after backwardation days are often higher (rebounds from stress), which would make the difference NEGATIVE. That would be recorded as the opposite finding and not traded.
- Power (assumptions, to be replaced by the actual group sizes and SD before the run): n about 4,750, SD about 100 bp/day, group split about 75/25 gives detectable difference 2.8 x 100 x sqrt(1/3,560 + 1/1,190) = 9.3 bp/day; at an 85/15 split it is about 10.7 bp/day. A real difference of a few bp/day would not be detectable. Expect a likely null.
- Overlap declaration: shares the SPX series with D1b and D3 (different rule, different timing); VIX data was used by the closed VIX-panic family idea only as a proposal, no return was computed. Prior 3-5%. N +1.

## E2: previous-session last half-hour continuation (intraday, NAS100)
- Data: NAS100 CFD 5-minute bars with spread, the agent file used by Family A, 2021-05-20 to 2026-11-17. Clock: America/New_York via zoneinfo for every time. Frozen early-close and holiday list: famA/calendar.json; the 78-bar test is kept as the data-gap net.
- Predictor (previous trading day d-1): return from the open of the 15:30 New York bar to the close of the 15:55 bar (the 15:30-16:00 half-hour). Monday's predictor is Friday's; the day before must be the previous full trading day, otherwise skip.
- Trade (day d): the SAME sign (continuation), entered at the open of the 09:30 bar and exited at the close of the 09:55 bar (10:00 New York). Each bar pays its own half-spread, entry and exit. No stop, no target, no financing. One trade per day. If the predictor return is exactly zero, skip and count.
- Metric: net return per trade in basis points; t with Newey-West 5 lags on the daily series. Descriptive only: gross mean, the realised half-spreads, per-third means, and the correlation of this spec's daily series with A6a and A6b.
- Pass (all): (a) t >= 2.8 in the claimed direction with positive net mean; (b) net mean >= +1.0 bp per trade; (c) positive net mean in >= 2 of 3 thirds (T1 2021-05-20 to 2023-03-31, T2 2023-04-03 to 2025-01-31, T3 2025-02-03 to 2026-11-17, same as Family A).
- Power (assumption): about 1,230 trades, SD of the 09:30-10:00 return about 40 bp (to be measured before the run, non-decisionally; the real first-half-hour SD may be lower) gives detectable mean 2.8 x 40 / sqrt(1,230) = 3.2 bp, before Newey-West inflation (about +18% at a variance inflation of 1.4).
- Overlap declaration, important: same instrument and window as Family A. The 15:30-16:00 returns were already used there as A6a/A6b TRADE returns and the 09:30-10:00 returns as the A6a PREDICTOR, so both legs have been seen in a different pairing and the sign pairing here is new. Family A returned no pass; the correlation with A6a/A6b is reported. Mechanism (overnight persistence of the closing imbalance) has no source I can verify; unverified, so prior 3%. N +1.

## Registration steps (only on the PM's "register", per spec)
1. Pre-create the N entry (941,557 -> 941,558 for the first, 941,559 for the second) in the ledger BEFORE the run.
2. Run the allowed pre-run checks and print counts and dates only.
3. Freeze the runner (deterministic script, spec version committed), then run ONCE.
4. Record the verdict against the frozen rule; opposite-sign findings are recorded only.
