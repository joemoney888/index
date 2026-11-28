# ChatGPT 6 blind scores of Round 2 packet (Sets S, T, U), pasted verbatim by the PM. Packet sent about 20:51 UK; pasted 20:53 UK (about 2 minutes). Authorship mapping not recorded here until all scorers are in. Provisional: Claude checks follow in the final scoring file.

I’ve identified the scoring rules: each new proposal in Part D receives **0–2 points** for source validity, power, pre-registerability, novelty and feasibility (10 maximum). Each set then receives a calibration bonus of +1 if its priors and treatment of weak evidence are honest. Invented citations incur −2 each; padding incurs −1. I’ll score S, T and U independently and won’t infer who wrote them.





## **Blind scoring results**

I checked the cited papers and the supplied repository material. The French weekend-effect paper, Andersen et al. (2003), and Savor & Wilson (2016) are real. Set T’s Lou–Polk–Skouras paper is also real, but its journal is **Journal of Financial Economics (2019), not Review of Financial Studies**.





### **Part D: proposal scores**

Each cell is scored `source / power / pre-registerable / novel / feasible`.

| Set   | Proposal                      | Scores            | Total    |
| ----- | ----------------------------- | ----------------- | -------- |
| **S** | Monday weekend effect         | 2 / 1 / 1 / 1 / 1 | **6/10** |
|       | Mega-cap earnings clusters    | 2 / 1 / 1 / 2 / 1 | **7/10** |
|       | Opening-gap continuation      | 0 / 1 / 1 / 2 / 2 | **6/10** |
| **T** | Macro-release momentum        | 1 / 1 / 1 / 1 / 1 | **5/10** |
|       | Overnight-only long           | 1 / 1 / 2 / 1 / 1 | **6/10** |
|       | SPX500 opening-range breakout | 0 / 2 / 2 / 0 / 2 | **6/10** |
| **U** | Monday gap reversal           | 2 / 1 / 1 / 2 / 1 | **7/10** |
|       | VIX term-structure regime     | 0 / 1 / 1 / 2 / 1 | **5/10** |
|       | Previous-session continuation | 0 / 1 / 1 / 2 / 2 | **6/10** |

**Why the main deductions:**

- **S – Monday effect:** French supports a historical Monday-return anomaly, but not necessarily the proposed intraday gap trade. The power calculation compares Monday observations with other days, while the actual rule is Friday-close to Monday-close. That mismatch costs a power point.
- **S – earnings clusters:** the paper exists and the extension is openly identified as the proposer's own. But 80 independent events and free, accurately timestamped earnings data need substantiation; the 49 bp detectable effect is large.
- **S – opening gap:** the proposer honestly admits having no reliable source. The arithmetic is reasonable under the stated assumptions, but the 350-event estimate and 1 bp round-trip cost are not verified.
- **T – macro momentum:** the papers are real, but they do not directly establish the proposed index-CFD five-minute directional rule. The event dates still need pinning, and release-time spread widening is estimated rather than measured.
- **T – overnight:** the source is real but the journal is wrong. The proposer correctly recognises that financing can consume most of the plausible gross effect.
- **T – SPX500 ORB:** the rule and power are clear, but it is a close mirror of the NAS100 opening-range test, so novelty scores zero.
- **U – Monday gap:** French is a relevant historical reference, but the paper does not establish a 09:30–10:00 NAS100 gap-reversal effect. The rule is reasonably specific, but the numeric cost per trade is missing.
- **U – VIX:** no named source is supplied, and the 4,800-observation history and regime proportions are assumptions needing verification.
- **U – continuation:** the rule is specific, but it has no cited supporting source and its 40 bp volatility assumption is not measured.

### **Calibration and session scores**

| Set   | Best proposal | Calibration | Session score |
| ----- | ------------- | ----------- | ------------- |
| **S** | 7             | +1          | **8/10**      |
| **T** | 6             | +1          | **7/10**      |
| **U** | 7             | +0          | **7/10**      |

- **S gets the lead** because its best proposal is reasonably sourced, identifies its extension beyond the literature, and openly acknowledges weak power.
- **T earns calibration** for explicitly identifying underpowered and correlated proposals, despite its citation error.
- **U does not earn calibration** because its claim that the +6 allowance is already exhausted is not established by the supplied prompt. It also omits numerical costs for all three new proposals.

## **Checks outside Part D**

**Part B – Idea 23:** All three sets fail to explicitly choose and justify the target, even though the prompt lists target as a free choice. Set T's limit-entry-with-market-fallback is more faithful to the video's pullback language, but it introduces a fill-selection issue. Set S and U prefer market entry, which is simpler but less faithful to that pullback description.

**Part C – Idea 24:** Set T is strongest. Its calculations use measured closing spreads and estimated one-minute ATRs, clearly label the ATR scaling as optimistic, and calculate the effect on the 1.27R target. However, its stated 115 in-session closes do not reconcile with the W11 instrument counts of 32 + 30 + 40 = 102. Set S is appropriately cautious but leaves key spread figures illustrative. Set U does not complete the requested calculation.

**Part A:** U's assertion that no more tests can be registered needs correction. The prompt establishes a total +6 cap, but does not itself establish that the allowance has been consumed. The current N ledger must settle that question.

**Speed penalty:** Not applied. The packet does not contain submission timestamps, so the 10/20-minute rule cannot be calculated fairly.

## **Final verdict**

Set S – first

**Set S: 8/10**\
**Set T: 7/10**\
**Set U: 7/10**

The main lesson is that the strongest answer is not necessarily the one proposing the most attractive-sounding strategy. It is the one that separates a real published finding from an unverified extension, gives honest power calculations, and does not disguise missing data as evidence.

I would retain the scores as provisional until the PM checks the event counts, cost estimates and N ledger against the underlying files.