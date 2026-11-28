# IDEAS_ROUND_2 blind packet (Session 2 Round 2)

Three anonymous answers to the same prompt (docs/IDEAS_ROUND_2_PROMPT.md). Labels are random; author identifiers and signatures removed, everything else unchanged, including each proposer's own tags and any errors. Score each set on the IDEAS_ROUND_1 rubric: source, power, pre-registerable, novel, feasible (0-2 each), per proposal in part D, plus calibration where the rubric allows. Verify before crediting. Do not guess authorship. Ten-minute rule applies.


---

# Set S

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


---

# Set T

## A. Open ideas

1. **Idea 1 (fade, pullback): No**: mirrors the closed breakout (t 2.45); MDE 0.16R (W1).
2. **Idea 7 (Kelly): No**: sizing multiplies no edge; calibration bar 0.51R at n=300 (W2).
3. **Idea 8 (options): No as test**: BXM look done (N +0); Cboe = N +5 of cap, zero CFD value.
4. **Idea 9 (constituent pre-market): No**: power fine (13bp, W3); data not free.
5. **Idea 10 (200-day): No: closed** (t 0.02).
6. **Idea 11 (valuation): No**: 25 years: MDE 10.6%/yr (W4); descriptive only.
7. **Idea 12 (vol-targeted sizing): No**: risk-shaping, no edge; phase-2 note.
8. **Idea 13 (ORB fade/pullback): No unless symmetry wanted**; MDE 0.19R, N +1 each (W1).
9. **Idea 14 (reopen 2/3/4): Maybe, phase 2**: power fixed (0.08R, W5); gappy data.
10. **Idea 17 (news): No registration**: no timestamped history; feed bars 62.8% at 120 days, 86.1% by 19 Dec (W6); phase 2.
11. **Idea 18 (harmonics + indicator): No**: 112,307 variants topped t 3.64 vs bar 5.32; combinations raise it.
12. **Idea 19 (forex sessions): No**: related window failed (t −0.31); delay half is plumbing (N +0).
13. **Idea 20 (harmonic memory): No for phase 1**: needs Joe's rule + 60 forward days; fresh-N on seen data is dishonest.
14. **Idea 21 (why price moves): No test**: not falsifiable.
15. **Idea 22 (per-market N): No test (governance)**: three indices≈1.07 looks (W7).

## B. Idea 23: free choices by calculation only

(a) **Entry: limit at range edge, market fallback after 12 bars**: the video's pullback ("a pullback entry gives a better price and a tight stop", W20); spread cost identical (one crossing/side).
(b) **Stop: opposite side of range**: just-beyond-edge costs ≈50% of R (W8); one range-width≈equal.
(c) **Partial: halfway to target** = 1R at 2R target / 1-width stop (W9); only if slice≥0.01 units.
(d) **EMA state (9 vs 21 on signal close), not cross-N**: no parameter, no look-ahead.
(e) **Levels: none primary;** if ever: previous-day high/low only (0 parameters).
(f) **Both directions**: long-only doubles MDE (W10).
(g) **Flat 16:00 New York.**
**Spec: NAS100 5-min; 09:30 NY 15-min range; first 5-min close beyond, once/day, (a)–(g), 30% partial then break-even, rest 2R; N +1 (levels +1 only if PM insists).** Kill: validation mean<+0.03R or day-clustered t<2.0; exam final 365 days at t≥2.8 NW(5); no re-tuning. 5-day sims: one regime.

## C. Idea 24: 1-minute/tick cTrader bot

**Yes as firewalled descriptive lab; no as edge test.** Measured (115 in-session closes): spread NAS100 1.5 pts/0.57bp, SPX500 0.4/0.55bp, US30 4.0/0.80bp (W11); at stop = 1×ATR(1-min): spread = 5.6%/7.8%/14.8% of R; 1.27R target nets 1.21R/1.19R/1.12R; break-even win rates 46.5%/47.5%/50.6% vs 44.05% random (W13); halve the stop: US30 nets 0.97R. Estimates optimistic (W12). Tick/depth history: forward-only. **cTrader depth = broker/LP quotes, not the exchange book** (verify). Firewall: **yes, N +0** (quarantine, one-way flow, zero decision-table rows); extracted rules = fresh +N. Clustering overstates power (W14).

## D. Three new ideas

**D1: Macro-release momentum (register first; N +1).** "On frozen 08:30 New York macro days (CPI, employment situation, retail sales; exact dates pinned from agency calendars: repo dates ±5-day estimates, W15), NAS100/SPX500 signal = sign(close−open) of the 08:30–08:35 NY 5-min bar; enter 08:35 open, both pooled, stop 0.5×5-min-TR20, target 1.5R, flat 10:00 NY, once/day." Real: announcement momentum peer-reviewed (ABDV 2003 AER; Savor–Wilson 2013 JF, magnitudes unverified); n≈213; MDE 0.23R (W16); cost ≈0.6bp+widening; kill: day-clustered t<2.8; prior 0.10.
**D2: Overnight-only long (maybe; N +1).** "Long SPX500+US30 from 15:55 NY close to next 09:30 NY open; pooled bp/day, net of one spread and published financing; long-only." Real: overnight split documented (Lou–Polk–Skouras, RFS). n≈1,300; MDE 5.5bp/day vs 4–6bp gross−2–3bp financing (est.): underpowered (W17). Kill: net≤0. Prior 0.10.
**D3: SPX500 ORB (cap permitting; N +1).** "Range = SPX500 09:30 NY 15-min bar; first 5-min close beyond, once/day; next-open entry, opposite-side stop, 2R, flat 16:00 NY." Closed NAS100 test mirrored: ≈second look at ρ≈0.9 (W18). n≈950; MDE 0.108R. Prior 5–6%.

## E. First test

**D1**: peer-reviewed mechanism + adequate events + data in hand + one-page freezable spec; the rest is closed, underpowered, or cannot conclude by 19 Dec.

---

## WORKINGS

**W0 — General formula.** MDE = t_crit × σ × √λ / √n, t_crit = 2.8, λ = 1.4 (NW(5) variance inflation — assumption, est.; results scale as √λ). "1R" = the stop distance. Word rule: A–E above ≈ under 700 words; workings unlimited.

**W1 — Ideas 1/13 power.** Inputs: 750 trading days (NAS100 5-min per backlog), trigger 60% → n = 450, σ = 1R. MDE = 2.8 × 1 × √1.4 / √450 = 3.313/21.21 = **0.156R**. At n = 300 (trigger 40%): 3.313/17.32 = **0.191R**.

**W2 — Idea 7 calibration bar (backlog arithmetic re-checked).** 2.8 × 1.3 × √(2/100) = 2.8 × 1.3 × 0.1414 = **0.515R** top-vs-bottom-third difference at 100 trades per third.

**W3 — Idea 9.** n = 650 (≈1,300 days × 50% fire), σ = 1% of price (est.). MDE = 2.8 × 0.01 × 1.1832/√650 = 0.03313/25.50 = **0.00130 = 13.0bp per event**.

**W4 — Idea 11.** Independent observations ≈ non-overlapping years, n = 25 (Damodaran annual series, memory), σ_annual = 16% (est., S&P 500 historical SD). MDE = 2.8 × 0.16 × 1.1832/√25 = 0.5298/5 = **0.1060 = 10.6%/yr**.

**W5 — Idea 14.** Sessions: 2010–2020 ≈ 2,400 (gappy pre-2013 discounts usable days) + 2021–2026 ≈ 750 1-min-equivalent → fire 55% → n ≈ 1,730. MDE = 3.313/√1750 = 3.313/41.83 = **0.079R**.

**W6 — Idea 17 hit-rate bar.** p* = 0.5 + 2.8 × 0.5/√n. n = 120: 0.5 + 1.4/10.954 = **62.8%**. n = 15 (trading days 30 Nov → 19 Dec): 0.5 + 1.4/3.873 = **86.1%**.

**W7 — Idea 22 effective looks.** k_eff = k/(1 + (k−1)ρ̄) = 3/(1 + 2×0.9) = **1.07** for three index tests at ρ = 0.9 (est.).

**W8 — Idea 23 stop arithmetic (NAS100).** Range-width estimate W ≈ √3 × ATR(5-min) (three bars, Brownian): √3 × 60.15 = 104.2 pts. Measured in-session spread (see W12) = 1.5 pts. Stop at opposite side (R ≈ 104.2): spread share = 1.5/104.2 = **1.4% of R**. Stop "just beyond the edge" at an illustrative 3 pts: 1.5/3 = **50.0% of R**. Inputs: ATR(5-min) median 60.15 (37 entries, BFG log).

**W9 — Partial placement.** Target 2R, stop 1R, entry 0R: halfway to target = (0 + 2R)/2 = **1R** — identical to the "1R" option; the choice adds zero DOF once the target is 2R.

**W10 — Two-sided vs long-only.** n 450 → 225; MDE = 3.313/√450 = 0.156R vs 3.313/√225 = 3.313/15.00 = **0.221R** (√2 larger).

**W11 — Spread measurement.** Source: `logs/index_events.csv` at `4b1185d`, `trade_closed` events, bid/ask at close time, in-session filter 14:00–21:30 UTC, medians: NAS100_USD n=32: 1.50 pts @ px 26,529 → 0.57bp; SPX500_USD n=30: 0.40 pts @ 7,222 → 0.55bp; US30_USD n=40: 4.00 pts @ 49,863 → 0.80bp. Caveats: close-time spreads (not release minutes); OANDA demo quotes; backlog idea-6 measured ≈0.4bp median on NAS100 per-bar — same order.

**W12 — ATR scaling.** ATR(5-min) medians from `order_placed` entries: NAS100 60.15, SPX500 11.41, US30 60.49 (n=37/36/45). ATR(1-min) ≈ ATR(5-min)/√5 (Brownian): NAS100 26.90, SPX500 5.10, US30 27.05 pts (est. — optimistic: real 1-min true ranges typically run smaller than the scaled value, so cost shares below are lower bounds).

**W13 — Idea 24 cost arithmetic.** Cost per round trip = 1 spread (cross half-spread at entry, half at exit). Cost share of R = spread/ATR(1-min): NAS100 1.50/26.90 = **5.6%**; SPX500 0.40/5.10 = **7.8%**; US30 4.00/27.05 = **14.8%**. Net 1.27R target = 1.27 − c: **1.214R / 1.192R / 1.122R**. Break-even win rate for +1.27R/−1R payoff with cost c: EV = p(1.27 − c) − (1−p)(1 + c) = 0 → p* = (1 + c)/2.27: **46.5% / 47.5% / 50.6%**. Driftless random-walk hit probability: p_rw = 1/(1+1.27) = **44.05%**. Required edge above chance: **+2.5 / +3.5 / +6.5 percentage points**. At R = 0.5×ATR(1-min): costs 11.2% / 15.7% / 29.6% of R; US30 net target 1.27 − 0.296 = **0.974R** — the target no longer covers cost plus stop.

**W14 — Clustering.** 118 `order_placed` over 6 event days (19–27 Nov) = 19.7 entries/day (median 21.5); consecutive 5-min entries on one index share regime — not independent.

**W15 — Macro calendar state.** `docs/us_macro_release_days_1993_2026.csv`: 2021–2026 rows = 216 (72 each CPI, employment situation, retail sales), unique days 213. Confidence column for those rows is rule-estimated ("est:rule-first-friday", "est:rule-10th-next-weekday, uncertainty ±5d", "est:rule-15th-nearest-weekday; source-page-moved") — exact dates must be pinned from the agencies' published calendars before freezing, or the signal bar is often noise.

**W16 — D1 power.** No-threshold registration: n = 213 release days (2021–2026), σ = 1R. MDE = 3.313/√213 = 3.313/14.59 = **0.227R**. (Threshold variant ≥0.5×ATR would fire ~50% → n ≈ 107 → MDE 0.320R — one reason the no-threshold version is the registration.) Cost floor: spread ≈ 0.55–0.57bp/leg normal; release-minute widening on CFDs est. 2–5× (unmeasured — measure from the bid/ask streams before freezing).

**W17 — D2 power.** n = 1,300 days/index (2021–2026), pooled two indices judged as one bp/day series, σ_overnight = 0.6% of price (est.; daily σ ≈ 1.0–1.2%, overnight share ~50–60% of variance). MDE = 2.8 × 0.006 × 1.1832/√1300 = 0.019878/36.06 = **0.000551 = 5.5bp/day**. Plausible gross effect 4–6bp/day (unverified, from the literature I am confident exists); financing on long index CFDs ≈ (benchmark + 2.5–3.0%)/252 ≈ 2.5–3.5bp/day at 2026 rates (est. — must be read off the broker's schedule); one spread/day ≈ 0.6–0.8bp. Net expected effect ≈ 4–6 − 2.5–3.5 − 0.8 ≈ 0–2.7bp/day < MDE → **likely underpowered**; registered only if the PM wants the definitive net answer.

**W18 — D3 power.** SPX500 5-min 2021–2026 ≈ 1,300 days × ~72% trigger (backlog NAS range 55–75%) → n ≈ 940. MDE = 3.313/√950 = 3.313/30.82 = **0.108R**. Correlation caveat: ρ(NAS100, SPX500) ≈ 0.9 → this is ≈1.07-effective-looks territory with the closed NAS test (W7 logic), not a fresh hypothesis.

**W19 — N ledger.** Prompt states N ≈ 941,555; the backlog's Idea-22 note (28 Nov) states 941,557. Δ = 2 — immaterial to every conclusion here; flagging for the PM to fix the ledger before the 5 Dec freeze. This reply: **N +0**. If adopted: D1 +1, D2 +1, D3 +1, Idea-23 spec +1 → +4 of the +6 cap, +2 reserve.

**W20 — Transcript and quotes.** The video transcript is not committed to the repo; the "fixed by the video" lines and the quoted pullback line come from the backlog's Idea-1/Idea-23 entries (agreed by the PM and Claude). The PM holds the transcript and should verify the quote before freezing the Idea-23 spec. TR20 (used in D1) = median 5-minute true range of the prior 20 sessions.

**Sources.** Andersen, Bollerslev, Diebold & Vega (2003), *American Economic Review* — announcement price discovery; Savor & Wilson (2013), *Journal of Finance* — scheduled-announcement premium; Lou, Polk & Skouras, *Review of Financial Studies* — overnight vs intraday returns. I am confident all three exist; exact volume/page details unverified (mark). BXM descriptive numbers: existing repo note, zero-N. All cost/ATR/spread figures: repo data, this session, script `scripts/session2_round2_calcs.py` (rerunnable).


---

# Set U

The key constraints are clear: preserve the frozen test rules, do not spend more than six additional trials, show every calculation in a separate **WORKINGS** section, and treat “no further idea is worth testing” as a valid conclusion. The work must remain paper/demo-only, with no claim of proven profitability.

I also checked the six named project documents and the full idea backlog in your public repository. One important correction to the brief: the repository records that **the +6 further-trial allowance has already been used**—Family A used +3 and Family B/ORB used +3. So the remaining ideas can be assessed and prepared, but none can be registered under that original allowance.

The repository also contains later decisions that change how some ideas should be treated: the daily 200-day trend was tested; the official-series turn-of-month result passed its frozen threshold but was not established; and the news, harmonic, market-memory and 1-minute bot ideas remain queued or exploratory.

## **A. Open ideas**

| Idea                            | Decision  | Main reason                                                                                                                                                            |
| ------------------------------- | --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 – Fade / pullback             | **No**    | Breakout already scored t=2.45. A mirror fade or pullback is another look, with only a large effect detectable.                                                        |
| 7 – Confidence/Kelly            | **No**    | Sizing cannot manufacture an edge. Calibration needs a strong score separation.                                                                                        |
| 8 – Options vs CFDs             | **No**    | Cboe strategy indexes are available, but the proposed comparison costs +5 N and hypothetical index returns may flatter execution.                                      |
| 9 – Constituent pre-market      | **No**    | Suitable free historical constituent pre-market data is not established.                                                                                               |
| 10 – Daily 200-day              | **Maybe** | Already tested and failed on a data source later found to contain bad closes. A clean official-series replication would be a new test, not a rescue of the old result. |
| 11 – Valuation tilt             | **Maybe** | CAPE history is potentially available, but the rule and valuation data need defining; likely a slow, low-frequency effect.                                             |
| 12 – Volatility targeting       | **No**    | A risk-control technique, not evidence of predictive return.                                                                                                           |
| 13 – Fade / pullback variants   | **No**    | Low prior and limited power; each costs another N.                                                                                                                     |
| 14 – Longer-history reopens     | **No**    | Fragmented historical coverage and substantial overlap with earlier ideas.                                                                                             |
| 17 – News scoring               | **Maybe** | Worth forward, read-only logging; not historical backtesting with an LLM that may know subsequent events.                                                              |
| 18 – Harmonics + indicator      | **No**    | 112,307 standalone variants produced no pass; a combination adds another look.                                                                                         |
| 19 – Forex session timing       | **No**    | Fixing execution frequency is engineering, not a new strategy edge.                                                                                                    |
| 20 – Harmonics as market memory | **Maybe** | A genuinely new, forward-only hypothesis could be explored, but it needs one precise rule first.                                                                       |
| 21 – Understanding price moves  | **No**    | Too vague to score or falsify as currently written.                                                                                                                    |
| 22 – N per market               | **No**    | Would weaken the overall multiple-testing protection; correlated indices are not independent.                                                                          |

The backlog supports these distinctions, including the previous power estimates and queued status.

## **B. Idea 23 – video strategy v2**

My calculation-led choices would be:

- **Entry:** market at the next bar open. It follows the stated breakout signal and avoids uncertain limit-fill assumptions.
- **Stop:** opposite side of the opening range. It is objective and directly tied to the range being broken.
- **Partial:** 1R. This is halfway to the stated 2R target, with the video’s 30% partial.
- **EMA:** require the 9/21 crossover in the breakout direction on the signal bar. No arbitrary multi-bar look-back.
- **Levels:** previous-day high and low only. Objective and fewer degrees of freedom than discretionary swing levels.
- **Direction:** both long and short.
- **Time exit:** 16:00 New York.

The 30% partial and 2R final target are already specified in the backlog; they should not be treated as new choices.

I would freeze one combined specification for research purposes, with the EMA and level filters separately identified so their incremental contribution is measurable. However, the registration allowance is exhausted. No run should be authorised under the original Phase 1 cap.

## **C. Idea 24 – cTrader 1-minute/tick bot**

**Technically viable as a separate experiment, but not yet demonstrated economically viable.**

The repository establishes that BFG's 5-minute parameters cannot simply be transferred to 1-minute data, that a separate always-on runner would be needed, and that cTrader index-CFD depth is broker-quoted liquidity rather than the exchange order book.

I cannot honestly calculate the requested NAS100 and SPX500 spread/ATR percentages from the supplied prompt or repository documents: they do not contain the corresponding 1-minute ATR and spread observations for the 96 entries. Inventing typical values would undermine the experiment.

The required calculation is:

- Spread share of ATR = full quoted spread ÷ 1-minute ATR.
- Spread cost in R = full spread ÷ stop distance.
- Net 1.27R target, before other costs = 1.27R - \text{spread cost in R}.

The missing inputs are the timestamped bid/ask spread, 1-minute ATR, and stop distance for each instrument. A read-only measurement is appropriate. Keep this bot firewalled from Phase 1 and do not let its results alter N, the luck bar or existing rules.

## **D. Three new research candidates**

These are proposals, not established effects.

1\. **Monday opening-gap reversal.** At 09:30 New York on Monday, fade the NAS100 gap from Friday's 16:00 close; exit at 10:00. Possible rationale: weekend information and the documented weekend effect (French, 1980); direct application to this precise intraday rule is unverified. Free OANDA 5-minute data; approximately 260 events over five years. Estimated detectable effect around 7 bp. Cost: two spread crossings. Kill if net mean is non-positive or t below 2.0. Prior: 3%. N +1.

2\. **VIX term-structure regime.** At the previous close, compare VIX3M with VIX; hold SPX for the next session only when VIX3M exceeds VIX. Rationale: volatility-risk regimes; the directional effect needs testing. Free Cboe/FRED daily series, approximately 4,800 days since 2007, subject to availability and cleaning. Detectable difference roughly 9 bp under the assumptions below. Cost: two spread crossings. Kill if net conditional difference is below 2 bp or t below 2.0. Prior: 5%. N +1.

3\. **Previous-session final-half-hour continuation.** Use the sign of NAS100's 15:30–16:00 New York return to determine direction for the next session's 09:30–10:00 window. This tests overnight persistence, not the existing same-day intraday-momentum rule. Free 5-minute OANDA data; approximately 1,250 observations. If return SD is 40 bp, detectable mean is about 3.2 bp. Cost: two spread crossings. Kill if net mean is non-positive or t below 2.0. Prior: 5%. N +1. The mechanism is unverified.

## **E. First choice**

I would choose **none for Phase 1**: the allowance is exhausted, and the strongest responsible next step is to finish the frozen evidence and report before opening Phase 2.

## **WORKINGS**

**Existing project power calculations**

1\. Idea 7, confidence score:

- SD = 1.3R; 100 trades in each comparison group.
- 2.8 \times 1.3 \times \sqrt{2/100}
- Detectable top-versus-bottom difference = **0.515R**.

2\. Idea 13 / 23 opening-range variants:

- Assumed events = 450; SD = 1R.
- 2.64 \times 1/\sqrt{450}
- Detectable mean = **0.124R**.

3\. Idea 23 event range:

- 750 sessions × 55% = 412.5 events.
- 750 sessions × 75% = 562.5 events.
- Detectable mean at 450 events = **0.124R**; fewer filtered events mean weaker power.

**New candidates – illustrative assumptions, not measured results**

4\. Monday gap:

- 5 years × approximately 52 Mondays = 260 events.
- Assumed SD = 40 bp.
- 2.8 \times 40/\sqrt{260} = **6.97 bp**.

5\. VIX term structure:

- Assumed total observations = 4,800.
- Assumed 75% contango = 3,600; 25% backwardation = 1,200.
- Assumed daily SD = 100 bp.
- 2.8 \times 100 \times \sqrt{1/3600+1/1200} = **9.34 bp**.

6\. Previous-session continuation:

- 5 years × approximately 250 sessions = 1,250 events.
- Assumed SD = 40 bp.
- 2.8 \times 40/\sqrt{1250} = **3.17 bp**.

7\. Spread / ATR:

- q = \text{spread}/\text{ATR}_{1m}.
- If stop distance is k \times ATR_{1m}, spread cost = q/k R.
- Net 1.27R target = 1.27-q/k R, before slippage and other costs.
- Actual NAS100 and SPX500 values remain **uncomputed** pending the missing observations.

**N reconciliation**

- Family A: +3.
- Family B and ORB: +3.
- Total further N: 3+3=6.
- Remaining allowance: 6-6=0.

**Bottom line:** the prompt can be answered honestly, but the cTrader cost comparison and the three proposed ideas' power estimates must remain explicitly provisional until their raw data and assumptions are verified.
