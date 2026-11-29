# E1: VIX term-structure regime. FROZEN and REGISTERED 29 Nov 2026 (about 01:35 UK) on the PM's instruction "register E1". NOT RUN: waits for the VIX3M data file.
Registered by Claude Sonnet 5.5 before any return is computed on this rule. N: 941,557 + 1 = **941,558** pre-created here, before the run. Luck bar at N 941,558: sqrt(2 ln 941,558) + 0.5 = 5.75. E2 stays an unregistered draft (docs/FAMILY_E_SPEC_DRAFT.md), N not spent.
Data status: held outside the repo: official S&P 500 daily close (1975-01-02 to 2026-11-20) and Cboe VIX daily (1990 to 2026-11-20, last close 35.89). NOT held: VIX3M daily close (Cboe VIX3M_History or FRED VXVCLS, from Dec 2007). The PM supplies it; Claude does not fetch or sign up for anything. Window ends 2026-11-20 whatever the file contains; later days are forward and are not tested.
No decision text below is changed from the draft; the only edits are this header and the removal of the E2 section.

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

