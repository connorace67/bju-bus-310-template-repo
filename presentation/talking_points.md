# Final Presentation: Talking Points (5 minutes)

Built to match the **BUS 310 Presentation Prep Guide** and the **judging sheet**. The guide's order is hook → data → method → key output → assumptions → interpretation → recommendation → limits.

**Deck:** [`BUS310_Final_Presentation.pptx`](BUS310_Final_Presentation.pptx), 12 slides. **Backup:** [`BUS310_Appendix_Data_Tables.pptx`](BUS310_Appendix_Data_Tables.pptx), 16 slides with every table and chart, kept open but out of the way. This script is also in each slide's speaker notes.

**Headline (memorize):** Houston wins on longer trips, not higher prices.

**One-sentence question (memorize):** Which city brings in the most collected revenue, and is the gap trip count or dollars per trip? It's for RideShare leadership, deciding where to put driver incentives, marketing and pricing.

**Read only the slide titles aloud. The story holds:**
1. Houston wins on longer trips, not higher prices
2. The answer in three numbers
3. The data: every completed trip in four cities over 30 months
4. Three questions we tested, one that mattered
5. Each city's gap to Houston is mostly dollars per trip
6. Houston and LA trips are 60% longer, and every city charges the same
7. Trip length and surge explain 90% of revenue per trip; the city adds almost nothing
8. What the methods assume, how we checked, and what we did
9. Next: two 60-day pilots, scaled only if they beat a control group
10. What this can't tell us yet, and how we'd find out
11. Stewardship guided the recommendation
12. Houston wins on longer trips, not higher prices

## Two versions

| Version | Slides | When |
|---|---|---|
| **5-minute** (about 4:50) | All 12 | Default |
| **3-minute** | 1 → 2 → 5 → 7 → 9 → 12 (headline, key output, interpretation, recommendation) | When a judge is short on time. Give each skipped slide one sentence at most. |

## Script (about 640 words, about 4:50 at 130–140 words a minute)

**1 · Hook and question (0:00–0:20)**
Hi, I'm Connor. Headline: Houston wins on longer trips, not higher prices. My question: which of our four cities brings in the most collected revenue, and is the gap about trip count or dollars per trip? It's for RideShare leadership, deciding where to put driver incentives, marketing and pricing.

**2 · The answer (0:20–0:40): Executives**
Houston collected $183,343, number one of four. 74% of the $146,636 gap between Houston and the other cities is lower dollars per trip; only 26% is fewer trips. Houston and LA trips average 22 km; New York and Chicago, 14. So we recommend pilots, not a rollout.

**3 · Data (0:40–1:05)**
The data: 20,000 RideShare trip requests, January 2022 to June 2024. I kept the 16,827 completed trips; joining payments and pickup city lost zero rows. One row is one completed trip. Revenue is money actually collected, so a failed payment counts as zero. I reproduced the instructor's baseline first: 16,827 trips, $35.93 mean fare.

**4 · Method (1:05–1:30): Data Leader**
I split the question into three branches. Branch one is the prediction: a regression that estimates a trip's revenue from its length and surge, trained on 13,462 trips and tested on 3,365 it never saw. Branches two and three are chi-square tests: do payment failures or cancellations happen more in some cities? They don't — so those can't explain the gap.

**5 · Key output: the gap (1:30–1:55): Executives**
Start here. Each bar is one city's gap to Houston, split in two: orange is fewer dollars per trip, grey is number of trips. New York actually runs more trips than Houston — the grey bar above zero — but collects $28.33 a trip against $41.37, so it trails by $46,344. Most of every city's gap is orange.

**6 · Interpretation: trip length, same prices (1:55–2:25): Partners**
What surprised me: I expected New York and Chicago to charge differently. They don't. All 20,000 trips follow one formula — $2.50 plus $1.10 a kilometer plus 20 cents a minute, times surge. Zero mismatches. What differs is how far people ride: Houston and LA average 22 to 23 km, New York and Chicago 14. About 45% of Chicago trips are under 10 km, versus 11% in LA.

**7 · Key output: the prediction, with uncertainty (2:25–3:00): Data Leader**
City alone explains 7% of revenue per trip. Add trip length and surge: 81%. The final model explains 90%, and on trips it never saw it misses by about $8. Holding city and surge constant, each extra kilometer goes with about $1.69 more per trip; we're 95% confident it's between $1.67 and $1.70. For the same trip, Houston earns about 17 cents less than Chicago, and that could be zero. The city premium is really trip length.

**8 · Assumptions (3:00–3:30): Data Leader**
I checked each assumption. The data was clean, with no rows lost in joins. Two didn't fully hold. The straight line curved, because surge multiplies the fare, so I added a length-times-surge term. Errors fan out on long trips, so I used robust standard errors; the answer didn't change. Failed payments skew the errors, but the ranking holds without them.

**9 · Recommendation (3:30–4:00): Partners**
This is a relationship, not proof of cause, so I recommend two 60-day pilots, not a rollout. Pilot one: marketing runs airport and cross-town promotions in New York and Chicago zones, measured against control zones — backed by slides five through seven. Pilot two: driver operations runs a retention offer in Houston and LA, where trips track active drivers. Scale only what beats the control.

**10 · Limits and next steps (4:00–4:20)**
What this can't tell us: profit — I'd want cost data next. Cause — the pilots would test it. A possible confounder is airport share or trip minutes. Within each zone type Houston still leads, and I'd add trip minutes next.

**11 · Stewardship (4:20–4:38)**
Three principles guided this: put resources where they bear fruit; one honest price for every rider — Proverbs 11:1 — which is what we found; and, like our course verse, discerning honestly between what the data shows and what it doesn't.

**12 · Close (4:38–4:50)**
So: Houston wins on longer trips, not higher prices. Two pilots, one price list. I'd love your questions — the full tables are in my appendix.

## Assumption sentences (assumption → check → result)

| Method | Assumption | How we checked | Result, in one sentence |
|---|---|---|---|
| Data quality | No duplicates, blanks or impossible values | Counted them; checked min and max; compared row counts | "None found: every completed trip has exactly one payment, and surge always stays between 1.0× and 3.0×." |
| Joins and grain | One row = one completed trip; joins don't add or drop rows | Row counts before and after each join | "20,000 requests → 16,827 completed trips, and both joins lost zero rows." |
| Regression: straight line | Revenue rises in a straight line with the predictors | Residuals-vs-fitted plot (appendix A8) | "It curved, because surge multiplies the whole fare, so we added a length × surge term and R² rose from 0.81 to 0.90." |
| Regression: even spread | Errors are about the same size everywhere | Residual plot | "Errors fan out on long trips, so we used robust standard errors; every conclusion stayed the same." |
| Regression: bell-shaped errors | Residuals roughly normal | Residual histogram | "There's a spike at $0 from 468 failed or refunded payments; with 16,827 trips the estimates hold, and the ranking doesn't change without them." |
| Regression: predictors not copies | Predictors aren't near-duplicates | Variance inflation factor | "All below 1.7, so city and distance aren't measuring the same thing." |
| Regression: independence | One trip's error doesn't depend on another's | Not formally tested | "Trips are separate rides, but repeat riders could be related; we'd check residuals over time next." |
| Chi-square | Each trip in exactly one cell; expected counts ≥ 5 | Expected-count table (appendix A9–A10) | "The smallest expected count is about 100, far above 5." |
| Population | The data represent the decision's population | Period and coverage | "It's every trip from Jan 2022 to Jun 2024 in these four cities, so we wouldn't apply it to new cities without more data." |

## Plain-language interpretations (use these words)

- **Coefficient:** "Holding city and surge constant, each extra kilometer goes with about $1.69 more per trip."
- **Confidence interval:** "We're 95% confident the per-km effect is between $1.67 and $1.70. For the same trip, Houston vs Chicago is −$0.17, somewhere between −$0.54 and +$0.20, so it could be zero."
- **R²:** "Trip length and surge explain about 90% of the variation in revenue per trip. The rest is things like trip minutes and failed payments."
- **Test-set accuracy:** "On 3,365 trips the model never saw, it misses by about $8 on a typical trip."
- **p-value (chi-square, payments):** "If payment failures really were the same in every city, differences this large would show up about 59% of the time, so we treat them as noise."
- **Effect size:** "Cramér's V is under 0.02, so even the cancellation difference (p = 0.07) is tiny: 14–16% in every city."
- **The key chart:** "Start here: each bar is one city's gap to Houston, and most of it is orange, meaning fewer dollars per trip."

## What → so what → now what

- **What:** 74% of the $146,636 gap to Houston is lower revenue per trip, and that goes with shorter trips (14 km vs 22 km) under one price list.
- **So what:** New York gives up about $60,000 through lower revenue per trip, even though it runs more trips than Houston.
- **Now what:** Marketing and partner ops pilot airport and cross-town promotions in New York and Chicago zones for 60 days and track $ per trip against control zones. Driver operations pilots a retention offer in Houston and LA. **Evidence:** slides 5–7.

## Judge questions: answer in one sentence, point to the board, then add detail

| Question | Answer (point to) |
|---|---|
| In one sentence, what question, and who needs it? | "Which city brings in the most collected revenue, and is the gap trip count or dollars per trip? RideShare leadership needs it to decide where incentives, marketing and pricing go." (slide 1) |
| Walk me through where these numbers came from. | "RideShare database → 20,000 requests → 16,827 completed trips → joined to payments and pickup city with zero rows lost → regression and chi-square tests → this chart." (slide 3) |
| What's the one thing to remember? | "Houston wins on longer trips, not higher prices." (slide 2) |
| What should the decision-maker do next, and what backs it? | "Two 60-day pilots: longer trips in New York and Chicago, driver retention in Houston and LA. Backed by this gap chart and the model." (slides 5, 7, 9) |
| What surprised you? | "Every city uses the exact same fare formula, with zero mismatches in 20,000 trips. My first story, that New York charges more per km, was wrong, and my Devil's Advocate check caught it." (slide 6) |
| Could something else explain this? | "Yes, airport share, time of day or trip minutes. Within each zone type Houston still leads, and the small city effects left in the model probably come from minutes per km; I'd add trip minutes next." (slide 10) |
| What can't your analysis tell us? What data next? | "Profit and cause. I'd want driver-pay and cost data, and the pilots would test cause." (slide 10) |
| Can you explain this chart? (any chart) | What it shows, the takeaway, one caveat. Rehearse every slide. |
| Another month: what would you add? | "Cost data, so I could rank cities by margin instead of revenue, plus trip minutes in the model." |
| What does your method assume, and did you check? | Use the assumption table above. (slide 8) |
| How sure are you? | "On trips it never saw, the model misses by about $8. The per-km effect is $1.67–$1.70 at 95% confidence." (slide 7) |
| Isn't distance only known after the trip? | "We treat it as the upfront route estimate: it's recorded even on cancelled trips and tracks straight-line distance (r = 0.94). Duration *is* excluded as leakage." |
| Why not logistic regression? | "The outcome, revenue per trip, is a number, so linear fits." |
| Did AI make these numbers? | "AI wrote the code, and every number was checked: instructor baseline reproduced, 52/52 automated checks, three numbers rebuilt a second way, and a blind recompute. Every prompt is disclosed in `docs/`." |
| A question you can't answer | "I don't know yet. Here's how I'd check: [the plot, variable or data]." The judging sheet rewards this answer. |

## Day of
- Open the deck on slide 1 in presenter view (notes visible). Have the appendix open in a second window.
- Stand facing the judge, greet them, give the headline first, and invite questions at the end.
- Rehearse at least three full times with a timer, once with someone interrupting you with questions.
- Practice once for a friend outside the class: if they can repeat the recommendation and its evidence back to you, you're ready.
