# Claude Sonnet 5.5: own answer to Session 2 Round 2 (ideas). Committed AFTER the PM confirmed the prompt was sent (28 Nov 2026, sent about 20:28 UK; committed about 20:45 UK). Wording sealed once committed.
Note on timing: first committed at 20:30 UTC (20:30 UK), about 2 minutes after the PM's send (about 20:28). The PM's clock decides the speed band; I do not claim one. (Header corrected in a follow-up commit; an earlier version wrongly said 20:45 and 'longer than 10 minutes'. Answer content unchanged.)

## ANSWER
**A. Open ideas** (power numbers are in WORKINGS)
- 1 (fade, pullback): no. The breakout closed at t 2.45; the fade is its mirror, N +1, prior at most 3%.
- 7 (Kelly sizing): no test; it multiplies an edge and ours is about -0.01R per trade.
- 8 (options vs CFDs): no; descriptive only, already judged unsuitable at this size.
- 9 (constituent pre-market): no; no data.
- 10 (daily 200-day): no; closed by D2 (t 0.02).
- 11 (valuation tilt): no; no free series that is long enough and independent.
- 12 (volatility-targeted sizing): maybe, as a zero-N descriptive risk control, never as an edge claim.
- 13: no. 14: maybe only for the cross-index divergence part (Idea 3), because 2013-2020 gives events; the rest no.
- 17 (scored news layer): maybe, forward log-only, N +0. Needs about 784 scored events to see a 55% hit rate at t 2.8, so about 1 to 3 years.
- 18 (harmonic patterns plus an indicator): no; too many free parameters, prior under 2%.
- 19 (forex session timing): no for now; no rule yet and every pair costs N.
- 20 (harmonics as market memory): no; forward-only, and do NOT reset N.
- 21 (agent understanding why price moves): no; not falsifiable as stated.
- 22 (N per market): yes as a bookkeeping rule only if the market list is registered first; the per-market bar must be stricter than 2.8 (3.14 for three markets).

**B. Idea 23 free choices (by calculation, no results looked at)**
(a) entry: market at the next bar open (zero extra parameters; a limit order creates a no-fill selection effect). (b) stop: the opposite side of the range (risk unit equals the range width, no parameter). (c) first partial: 1R, which equals halfway to a 2R target, so no extra choice. (d) EMA: 9 above 21 at entry (state, not a window; "cross within N bars" adds N). (e) levels: only objective ones, previous-day high/low and the 50% of the range; no swing-based definitions. (f) both directions (long-only adds an upward-bias look). (g) flat at the 16:00 New York close, same as Idea 1. Recommended frozen specs: base (range break, market entry, partial and break-even) is one spec; the EMA state filter is a second; levels a third. Register at most base plus EMA (N +2); skip levels. Kill rule: net mean below +0.03R or day-clustered t below 2.8 under realistic fills. Prior 3-5%. I did not re-quote the transcript lines here: fidelity is judged from the backlog's summary of what the video fixes.

**C. Idea 24 (1-minute, tick, depth on cTrader)**
Viable only as a separate exploratory bot, firewalled from Phase 1 (no effect on N). Cost drag is about 2.2 times larger than on 5 minutes (WORKINGS 2). The numbers say cost is survivable at a 1 to 2 point NAS100 spread but dependence between nearby trades cuts the power by about 2.2 times. The cTrader "Level 2" on index CFDs is the broker's own quoted depth, not the exchange book (my understanding from how CFD brokers work; not verified against cTrader's documentation). Needed first: real spread per minute (OANDA MBA candles, already used by our read-only scripts).

**D. Three new ideas**
1. **Monday (weekend) effect on SPY daily.** Rule: long SPY at Friday close, sell Monday close, vs holding other days, 1993-2024 daily. Source: French (1980), "Stock returns and the weekend effect", Journal of Financial Economics 8(1), 55-69 (confident). Likely arbitraged away. Prior 3%. N +1. Detectable about 9 bp (WORKINGS 3).
2. **Mega-cap earnings cluster days (NAS100).** Rule: hold NAS100 from the close before days when at least 3 of the 10 largest constituents report after the close, to the next close. Source idea: the earnings announcement premium (Savor and Wilson, Journal of Finance 71(1), 2016, confident about the paper; applying it to an index with a constituent count is my own extension, unverified). Free data: SEC 8-K dates. About 80 events in 5 years, so UNDERPOWERED (detectable about 49 bp). Prior 4%. N +1.
3. **Opening gap continuation (NAS100, 09:30 New York).** Rule: if the open is more than 0.5% from the prior 16:00 close, trade in the gap direction from the 09:30 open to 10:00; cost is the spread each way. Source: none I am confident of (retail folklore); UNVERIFIED. About 350 events in 1,400 days; detectable about 3.7 bp per event against a round-trip cost near 1 bp, so it is properly powered. Prior 4%. N +1.

**E. First test:** Idea 17 as a forward log-only run (N +0): it targets the best documented failure (BFG on 23 Nov), costs no N, and nothing registered above has a prior over 5%.

## WORKINGS
1. **Minimum detectable effect.** MDE at t 2.8 = 2.8 x sigma / sqrt(n). With 80 percent power use (2.8 + 0.84) = 3.64. Daily index sigma assumed 120 bp (illustrative). n = 1,400: 2.8 x 120 / 37.4 = 9.0 bp; with power 3.64 x 120 / 37.4 = 11.7 bp. Idea 17 hit rate: need 0.05 / sqrt(0.25/n) >= 2.8, so n = (2.8 x 0.5 / 0.05)^2 = 784. Idea 22: two-sided p at t 2.8 is 0.0051; Bonferroni for k = 3 gives 0.0017, which is z about 3.14.
2. **Idea 24 cost.** BFG median 5-minute ATR at entry from logs/index_events.csv: NAS100 60.15 points (37 entries), SPX500 11.41 (36). Assuming random-walk scaling, 1-minute ATR is about ATR5 / sqrt(5): NAS100 26.9, SPX500 5.10. With BFG's stop of 2.98 ATR the risk unit is 80.2 and 15.2 points. Spread cost per round trip in R = s / R. NAS100: s = 1 gives 0.0125R; s = 2 gives 0.025R; s = 4 gives 0.050R. (5-minute: R = 179 points, so s = 2 gives 0.011R; ratio sqrt(5) = 2.24.) The spreads s are illustrative, not measured. Power: 5 trades a day x 250 = 1,250 events, MDE = 2.8 / sqrt(1,250) = 0.079R; with 0.3 correlation between nearby trades, design effect = 1 + 4 x 0.3 = 2.2, effective n = 568, MDE = 2.8 / sqrt(568) = 0.117R.
3. **Idea 23 variance.** Partial 30 percent at 1R, then break-even, rest to 2R. Random-walk outcomes: -1R with probability 0.5; +0.3R with 0.25; +1.7R with 0.25 (0.3 x 1 + 0.7 x 2). Mean = -0.5 + 0.075 + 0.425 = 0. Variance = 0.5 + 0.25 x 0.09 + 0.25 x 2.89 = 1.245, sd 1.116R. Plain 2R target, no partial: -1R with 2/3, +2R with 1/3; mean 0; variance = 2/3 + 4/3 = 2.0, sd 1.414R. With 450 events: MDE partial = 2.8 x 1.116 / 21.2 = 0.147R; plain = 2.8 x 1.414 / 21.2 = 0.187R. So the partial exit lowers the variance by 21 percent; that lowers the detectable mean but is not evidence of edge. Idea 1 power note (about 450 events, 0.12R at sd 1R) is from the backlog.
4. **D1 (Monday effect).** Monday vs other days: about 1,600 Mondays and 6,400 others in 8,000 days. SE = 120 x sqrt(1/1,600 + 1/6,400) = 120 x 0.02795 = 3.35 bp; MDE = 2.8 x 3.35 = 9.4 bp.
5. **D2 (earnings clusters).** n about 80; MDE = 2.8 x 120 / sqrt(80) = 37.6 bp; with power 3.64 x 120 / 8.94 = 48.8 bp.
6. **D3 (gaps).** 30-minute sigma assumed 25 bp (illustrative); n = 350; MDE = 2.8 x 25 / sqrt(350) = 3.7 bp.
All sigma figures marked illustrative are assumptions, not measured values.
