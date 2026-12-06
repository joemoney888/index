# Claude continuity file (backup in case the chat is lost)
Updated 22 Nov 2026 01:05 UTC (session closed). To resume: start a new Claude session, attach/point it at this file and `docs/HANDOVER.md`, and say "continue from CLAUDE_CONTINUITY". No keys or tokens are stored here and none should ever be.

## The project and the owner
The PM (UK, Europe/London). Documented paper-trading/AI experiment. Two agents: **Blue Falcon** (old ORB agent, private repo `joemoney888/gbpusd-paper-agent`, first OANDA practice account, runs to about 24 Nov) and **Blue Falcon Green, BFG** (US-index mean reversion, public repo `joemoney888/index`, second OANDA practice account, cron-job.org -> workflow_dispatch every 5 min, `index.yml`). Reviewers: GLM 5.3 (active), ChatGPT 6 (invited, onboarding in `docs/HANDOVER_GPT6.md`), DeepSeek and K3.1 retired. The PM pastes reviewer replies; Claude commits them and grades them neutrally.
The PM's style: plain English, short, action over talk; "chuck it at the wall and see what sticks"; dislikes wasted compute; decides spending himself.

## Standing rules (never break)
Demo/paper only; no manual trades on practice accounts; keep the Blue Falcon repo private; never put keys in chat; Claude must not contact third parties, sign up, subscribe or accept terms for the PM; no strategy details in outreach; LIMITS=on before any real money; nothing justifies real money; bars only rise (N counter, luck bar sqrt(2 ln N)+0.5) - never lowered; no overclaims ("no gross miscalibration detected", never "calibrated"; never "no drift at any horizon").

## State of the science
BFG has no demonstrated edge: backtest edge was an artefact of idealised trailing-stop fills; realistic about -0.01R/trade over 2 years (+0.013R last year). Entry line closed (B.1/C.2). Test 4 shuffle calibration: 0/20 false finalists. Long-term yearly trend rule vs buy-and-hold: FAIL (`longterm/`). XND options and longer-dated option structures: unsuitable at this size (costs and contract granularity). Family A (A5, A6a, A6b) spec v1.1 is frozen, NOT RUN: `docs/FAMILY_A_SPEC.md`, calendar `famA/calendar.json` (written from memory of the public NYSE calendar - must be checked against the official page before the run). N is 941,542 now, pre-create 941,545 before the Family A run. Cap: at most +6 further N, write-up by 2026-12-19. New rule ideas: reviewers may propose; run only after a second reviewer and the PM sign off.

## Monday (23 Nov) checklist - DONE items 1-4 (details in docs/HOUSEKEEPING_2026-11-23.md)
1. DONE: OANDA runs green. 2. DONE: found and fixed the trade_closed logging bug (CSV quoting); first 8 closed trades reconciled; realized_pl is GBP. 3. DONE: stop_1min.py bar-count time exit, results unchanged. 4. DONE: ledger recount 943,542 vs 941,542 (TREND run 2,000), bar unchanged; data-gap scan found 3 unusual days (2022-05-04, 2022-05-12, 2026-02-04).
5. OPEN: Family A pre-run checklist (no outcome looks): decide the amendment proposal first (docs/FAMILY_A_AMENDMENT_PROPOSAL.md, option A or B; external NAS100 data held in the PRIVATE repo, sealed 2016-11-15 to 2021-05-18), ledger/N pre-create, bar coverage, early-close verification (calendar from the NYSE page), spread sanity, timezone unit tests, freeze the runner, run ONCE, record verdicts.
6. OPEN, needs the PM: switch on optional compounding sizing: repo variables `INDEX_COMPOUND=true` and `INDEX_COMPOUND_START=<ISO timestamp>` (default off; log it in `docs/NOTES_FOR_GLM.md`).
7. DONE earlier: GPT6's first review graded. Session 2 league: data round done (ChatGPT 6 5, GLM 3, Claude Sonnet 5.5 1).

## Things built recently (22 Nov)
Weekly R-only report: workflow `weekly_report.yml` in the private repo (Fridays 21:30 UTC), script `report/eod_report.py`, output `reports/weekly/<date>/` (weekly and daily total R for both agents; no pound figures). Chart labels in R (`index_chart.py`, `agent/review.py` in the private repo). `list_instruments.py` read-only lister (the BFG account trades 123 instruments: 34 CFDs, 21 metals, 68 currencies; 15 index CFDs).

## Scheduled tasks (Claude scheduling tool)
Daily error review (08:41 Europe/London, read-only report); reminder 1 Dec 2026 09:00 UTC review of the AI shadow test; reminder 9 Feb 2027 to renew the cron-job.org GitHub token (expires 16 Feb 2027).

## Where things are
Public repo `joemoney888/index`: `agent/` engine, `search/` ledgers and calibration, `ftmo/`, `forward/`, `famA/`, `longterm/`, `report/`, `docs/` (HANDOVER, NOTES_FOR_GLM, REPLIES_FROM_GLM, FAMILY_A_SPEC, IDEA_BACKLOG, HANDOVER_GPT6). Private repo: old agent, 5-minute data for 11 markets (NAS100 etc., 2021-05-19 to 2026-11-18), macro data (VIX, yields), weekly reports. Tests: `python -m pytest -q tests` (13 pass). Use the GitHub REST API (`gh api`), not GraphQL, from Claude sessions.

## Open decisions with the PM
Test 5 (flip logging) skipped unless asked; optional idea 1 (N+1) and a Fed-announcement family (N+2) only after Family A; optional email/notification of the weekly report; whether to check XND spreads on an IBKR paper account (the PM would need to open it). [UPDATE 23 Nov: Family A RUN and CLOSED, all three failed; see docs/FAMILY_A_SPEC.md RESULT]


## Session close, 22 Nov 2026 (01:05 UTC): what happened after the first version of this file
- Reviewers: GLM 5.3 and ChatGPT 6 (onboarding `docs/HANDOVER_GPT6.md`; replies verbatim in `docs/REPLIES_FROM_GLM.md` and `docs/REPLIES_FROM_GPT6.md`). Monthly league table `docs/LEAGUE_TABLE.md`: 1st 5 points, 2nd 3, 3rd 1. After rounds 1 (ideas) and 2 (cross-audit): GLM 10, Claude Sonnet 5.5 4, ChatGPT 6 4. Speed rule from round 2: reply within 10 minutes none, over 10 up to 20 minutes -1, over 20 -2; Claude commits its own work only after the prompt is sent; errata within 30 minutes carry no penalty; blind packets carry wording unchanged. Next round: the PM decides (not started).
- Ideas round 1 result: no idea is testable above about 35 bp per event; none justifies spending the remaining +3 N. Family A first; fold any announcement-day idea into the Fed family later. Files: `docs/IDEAS_ROUND_1.md`, `docs/IDEAS_ROUND_CLAUDE.md`, `docs/IDEAS_ROUND_1_BLIND.md`, `docs/ROUND2_CLAUDE_AUDIT.md`.
- Built: optional compounding position size (OFF; repo variables INDEX_COMPOUND and INDEX_COMPOUND_START); R-only weekly report (private repo workflow `weekly_report.yml`, Fridays 21:30 UTC); chart labels in R; `list_instruments.py` (BFG account trades 123 instruments, 15 index CFDs, no stock CFDs).
- Research done: XND options unsuitable at this account size (forecast annual R strongly negative for long, short and spread; contract granularity; CFD better for this agent); long-term yearly trend rule vs buy-and-hold FAIL (`longterm/`, labels fixed, results identical); legal and tax questions answered in general terms only (not legal or tax advice).
- Record fixes: GLM Round G was missing from the repo copy and is now inserted; GPT6 replies saved verbatim; the pre-FOMC weakening paper is Kurov, Wolfe and Gilbert, Finance Research Letters 40 (2021) 101781 (not the JFQA 2019 paper).
- Still open for Monday: the checklist above (OANDA runs resumed, reconcile `trade_closed`, clock-based time exit fix, ledger audit, Family A pre-run checks and the single run, switch-on of compounding after reconciliation).

[UPDATE 23 Nov: Family B/ORB run; F1 promising but unconfirmed, F2 and ORB closed; N 941,548; +6 cap used. See docs/FAMILY_B_SPEC.md]

[UPDATE 23 Nov: F1b A and B both failed; F1 not established; N 941,550]

[UPDATE 23 Nov: F1 forward log added (forward_fomc.py, docs/FORWARD_F1.md); no orders; first event 9 Dec 2026]
[UPDATE 29 Nov: E1 (VIX term-structure) registered, N 941,558, not run, waits for the VIX3M file. See docs/FAMILY_E1_REGISTRATION.md]
[UPDATE 29 Nov: E1 run once, FAIL (diff -1.32 bp/day, t -0.13), closed; N 941,558. See docs/FAMILY_E1_REGISTRATION.md]
[UPDATE 29 Nov: Idea 23 base (partial+BE on ORB) registered N 941,559 and run once: PASSES frozen rule (t 2.81, +0.078R) but NOT established (same trades as closed ORB, below luck bar). See docs/IDEA23_BASE_REGISTRATION.md]
[UPDATE 5 Dec: Blue Couch 5m ORR (opening-range dip-and-reclaim, long only) registered N 941,560 (+1 on the 29 Nov figure; check no other entry since), run once via Actions > orr. See docs/BLUE_COUCH_ORR_REGISTRATION.md]
[UPDATE 5 Dec: famORR (5-min opening-range dip-and-reclaim) run once: CLOSED (mean +0.018 R, t 0.66). ORR-1m (same signals, 1-minute management) registered N 941,561 before its run. See docs/ORR_1MIN_REGISTRATION.md]
[UPDATE 5 Dec: Trading Ranch five-rule out-of-sample test (Pink Piggie, Sunrise, Golden Sunrise, Tokyo, Double Greenie; OG ORB as descriptive control) registered N 941,566 (+5 on 941,561), NOT YET RUN. OOS sample 2021-05-20 to 2024-12-31. See docs/RANCH_OOS_REGISTRATION.md]
[UPDATE 5 Dec: Trading Ranch five-rule OOS test RUN ONCE (N 941,566): ALL FIVE CLOSED. OOS 2021-05-20 to 2024-12-31 mean R: Pink Piggie -0.038 (t -0.61), Sunrise +0.001, Golden Sunrise -0.022, Tokyo -0.030, Double Greenie +0.054 (t 1.00, null mean +0.191). In the vendor window 2025-26: Sunrise +0.131, Golden +0.281, Greenie +0.135, Tokyo +0.048, Pink -0.013. OG control win/BE/loss 38/28/34 (not the video's 55/22/22). See famRANCH/RESULT.md]
[UPDATE 5 Dec: FTMO Fair Value Gap retest registered, three gap-size variants (0.25/0.5/1.0 x ATR), N 941,569 (+3 on 941,566), NOT YET RUN. See docs/FVG_REGISTRATION.md]
[UPDATE 5 Dec: FVG retest RUN ONCE (N 941,569): ALL THREE VARIANTS CLOSED. OOS 2021-05-20 to 2024-12-31 mean R: V025 +0.055 (t 1.62), V050 +0.062 (t 1.57), V100 -0.010; both small variants missed t 2.8 and the random-entry null (97.5th +0.139/+0.180). Replication 2025-26: +0.010 / -0.033 / +0.132 (no drift story). See famFVG/RESULT.md]
[UPDATE 6 Dec: SPX dealer-gamma daily association study (Tradytics history; negative gamma vs next-day absolute move beyond prior volatility) registered N 941,570 (+1 on 941,569), association not a trading rule. Spec in bot-contest research/options/GEX_DAILY_STUDY_REGISTRATION.md. Forward logger research/options_log.py started 6 Dec.]
[UPDATE 6 Dec: SPX dealer-gamma daily association study RUN ONCE (N 941,570): CLOSED. 357 days 2025-07-07 to 2026-12-03; extra next-day absolute move on negative-gamma days after prior volatility +0.017 pp (NW t 0.23; halves -0.219/+0.230; null 97.5th +0.122). Result: bot-contest research/out/options_gex_study.md. Forward logger collecting since 6 Dec.]
[UPDATE 6 Dec: ORB 15m on M5 with tick-volume VWAP filter (V1 direction, V2 normalised slope, V3 slope+curvature, V4 slope+two closes, V5 distance cap; V0 plain control) registered N 941,575 (+5 on 941,570), NOT YET RUN. See docs/ORB_VWAP_REGISTRATION.md]
[UPDATE 6 Dec: ORB 15m on M5 + tick-volume VWAP variants RUN ONCE (N 941,575): V1-V5 ALL CLOSED. OOS 2021-05-20 to 2024-12-31 mean R: V0 control +0.058 (t 2.13), V1 +0.057, V2 +0.052, V3 +0.043, V4 +0.048, V5 +0.038 (t 0.93); none beat the random-entry null (97.5th +0.18/+0.12) or V0 by 0.05R. Replication 2025-26 V0 +0.068. See famORBV/RESULT.md]
