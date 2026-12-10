# Final Presentation: Talking Points (5 minutes)

**Deck:** [`BUS310_Final_Presentation.pptx`](BUS310_Final_Presentation.pptx), the 10 slides you present. **Backup:** [`BUS310_Appendix_Data_Tables.pptx`](BUS310_Appendix_Data_Tables.pptx), 16 slides holding every data table and chart (A1–A15), for Q&A and the grader. Every chart and table in both files is native, editable PowerPoint, and this script is in each slide's speaker notes.

**Design rule:** one idea per slide: a title that states the finding, one chart or big number that proves it, almost no other text. Anyone should get each slide in 5 seconds. The details are in your voice and in the appendix.

**Headline (one sentence):** Houston collects the most, $183,343, and 74% of the other cities' gap to it is lower revenue per trip, driven by shorter trips, not different prices, so we recommend two pilots rather than a company-wide change.

## Who's in the room and what each person needs

| Audience | What they want | Give them | Slides |
|---|---|---|---|
| **Executives** | Outcomes and decisions, not model details | The answer, the two pilots, what *not* to spend on | 2, 4, 10 |
| **Data leader** | Rigor: how we reached the answer | Branches, the prediction (A→B→C), leakage rules, assumptions, checks | 3, 6, 7, appendix |
| **Partner** | Tactical next steps | Trip mix, the 60-day pilots with owners and measures, driver value | 5, 8 |

## Run of show (5:00)

| Time | Slide | Lead with | Number to land |
|---|---|---|---|
| 0:00–0:15 | 1 · Title | The question and the one-line answer | $183,343 |
| 0:15–0:50 | 2 · The answer | **Executives**: two pilots, not a rollout | 74% of the gap is $ per trip |
| 0:50–1:20 | 3 · Branches | **Data leader**: one question, three branches | Branch 1 predicts; 2 and 3 rule out |
| 1:20–1:48 | 4 · Where the gap comes from | New York runs the most trips but ranks third | $60,422 per-trip gap |
| 1:48–2:21 | 5 · Why | **Partner**: same price list, different trip mix | 45% of Chicago trips under 10 km |
| 2:21–3:03 | 6 · The prediction | **Data leader**: the city premium disappears | R² 0.07 → 0.81 → 0.90 |
| 3:03–3:43 | 7 · Rigor and assumptions | What we ruled out, what we assumed, how we checked | Cramér's V < 0.02; 52/52 |
| 3:43–4:18 | 8 · Next steps | **Partner**: two 60-day pilots against control zones | ~$1,950 per active driver |
| 4:18–4:38 | 9 · Stewardship | Invest where it bears fruit; one honest balance | 0 fare mismatches |
| 4:38–4:55 | 10 · Close | Restate the recommendation, then open Q&A | — |

The script is about 670 words: roughly 4:50 at 140 words a minute, leaving a few seconds of buffer.

## Script by slide

**1 · Title (15 sec)**
"Our question: which of four cities brings in the most collected revenue, and is the gap about trip volume or revenue per trip? Short answer: Houston, $183,343, 31% of the total, and it wins on longer trips, not higher prices."

**2 · The answer (35 sec): executives**
"74% of the $146,636 gap between Houston and the other three cities is lower revenue per trip. Only 26% is fewer trips. Houston and LA trips average 22 km, New York and Chicago 14, and every city uses the same fare formula. So we recommend tests, not a rollout: a 60-day pilot of airport and cross-town promotions in New York and Chicago, and a driver-retention pilot in Houston and LA. No city-specific price, payment or cancellation changes."

**3 · Branches (30 sec): data leader**
"We answered it with three branches. Branch one is our prediction: a linear regression trained on 13,462 trips and tested on 3,365 it never saw. Branches two and three are chi-square tests on payment failures and cancellations. Each one moved the answer. The regression showed the gap is trip length, and the two tests ruled out collections and cancellations as causes."

**4 · Where the gap comes from (28 sec)**
"Each bar is one city's gap to Houston: orange is fewer dollars per trip, grey is number of trips. New York runs more trips than Houston, 4,836 to 4,432, yet ranks third. It collects $28.33 a trip against $41.37, a $60,422 per-trip gap. LA is the mirror image: the most per trip, the fewest trips. The two pieces add up to each city's gap exactly."

**5 · Why (33 sec): partner**
"The obvious guess is that some cities charge more. They don't. All 20,000 trips follow one formula: $2.50 plus $1.10 a kilometer plus 20 cents a minute, times surge. Zero mismatches. Hold distance constant and the four city lines sit on top of each other. The difference is mix: 45% of Chicago trips and 41% of New York trips are under 10 km, against 25% in Houston and 11% in LA."

**6 · The prediction (42 sec): data leader**
"These bars show how much of revenue per trip each model explains. Model A uses city alone: an R² of 0.07, and Houston and LA look $13 to $15 a trip richer than Chicago. Model B adds distance and surge: R² 0.81, and those premiums fall under a dollar. Model C adds distance times surge, because surge multiplies the whole fare: R² 0.90, and 0.91 on the held-out trips, with a typical error of about $8. Every predictor is known when a ride is requested. Fare, duration and payment status were left out as leakage."

**7 · Rigor and assumptions (40 sec): data leader**
"Payment failures, 2.5 to 2.9%, and cancellations, 14 to 16%, are the same in every city: Cramér's V under 0.02. Our assumptions: failed or refunded payments count as zero, a trip belongs to its pickup city, distance stands for the upfront route estimate, and this is every trip from January 2022 to June 2024, not a sample. We reproduced the instructor's baseline, passed 52 of 52 checks, and a separate AI agent recomputed every number blind."

**8 · Next steps (35 sec): partner**
"Because we found relationships, not proof of cause, we recommend pilots. Days 1 to 30: launch promotions for longer trips in selected New York and Chicago zones, and a driver-retention pilot in Houston and LA. Days 31 to 60: compare against control zones and scale only what wins. By day 90: add driver-pay and cost data so we can talk about profit. Each active driver brought in about $1,950 in Houston and LA over 30 months."

**9 · Stewardship (20 sec)**
"Two principles guided this. The Parable of the Talents: put resources where they bear fruit. And Proverbs 11:1, an honest balance: every rider in every city pays by the same rule. Growth should come from more good trips for drivers, not from squeezing them."

**10 · Close (17 sec)**
"So: Houston wins on longer trips, not higher prices. Pilot longer trips in New York and Chicago, pilot driver retention in Houston and LA, and keep one price list. Thank you. Every table is in our appendix."

## Pacing for 5 minutes
- **Speed:** about 140 words a minute. Pause after each key number.
- **Checkpoints:** be on slide 4 by 1:20, slide 6 by 2:20 and slide 9 by 4:20.
- **Running long?** Cut in this order: the LA sentence on slide 4 (about 8 seconds), the leakage sentence on slide 6 (about 8 seconds), and the driver-value sentence on slide 8 (about 8 seconds). The numbers stay on the slides.
- **Running short?** On slide 5, add: "A 20–25 km trip earns about $44 in every city."
- **Never cut:** the two pilots on slide 2, the three branches on slide 3, the R² ladder on slide 6, the assumptions on slide 7, and the close.

## Reading the key output in plain English
- **Regression:** "Once you account for how far people ride and the surge price, every city earns about the same per ride. The model's typical miss is about $8 per trip on trips it never saw."
- **Chi-square:** "Payment failures and cancellations happen at about the same rate in every city, so they aren't why some cities earn more."
- **Decomposition:** "For New York, more trips added $14,079, but lower revenue per trip cost $60,422."

## Q&A by audience

**Executives**
- *"Which city should get more investment?"* Revenue isn't profit, so we can't rank by margin yet. For revenue, the clearest levers are trip mix in New York and Chicago and driver retention in Houston and LA, which is why we're piloting those first.
- *"Why not just roll it out?"* We found relationships, not proof of cause. A 60-day pilot against control zones tells us whether it works before we spend at scale.
- *"Should we raise prices in New York and Chicago?"* No. Prices are already identical, and the gap is trip length. Any price change gets A/B tested first.

**Data leader**
- *"Isn't distance only known after the trip?"* We treat it as the upfront route estimate. It correlates 0.94 with straight-line pickup-to-dropoff distance and is recorded on cancelled trips too. Duration *is* excluded as leakage. It would push R² to about 1.0.
- *"Why do LA and New York keep small effects in Model C?"* +$0.77 and +$0.49, most likely from minutes per km. Duration is in the fare but deliberately left out of the model. These are not price differences.
- *"Why p-values on a full population?"* We lead with effect sizes (dollars, R², Cramér's V) and treat p-values as secondary.
- *"How do we know the AI didn't make up numbers?"* We reproduced the instructor baseline, passed 52/52 checks, matched 25/25 planning numbers, rebuilt three headline numbers with plain loops, and ran a blind recompute. Every prompt is logged in `docs/`.
- *"Why linear and not logistic?"* The outcome, revenue per trip, is a number. The yes/no outcomes (payment failure, cancellation) showed negligible city differences.

**Partner**
- *"What exactly do we pilot?"* Airport and cross-town promotions in selected New York and Chicago zones, measuring average km and $ per trip against matched control zones for 60 days. In parallel, a driver-retention offer in Houston and LA, measuring active drivers and trips per driver.
- *"Who owns what?"* The owners in the table are suggested roles. We'll confirm them with your team.
- *"What does a lost driver cost?"* About $1,950 in collected revenue over 30 months in Houston and LA, and about $1,400 in New York and Chicago.
- *"Do we need city-specific payment or cancellation fixes?"* No. Both rates are the same in every city, so handle them platform-wide.

## If you only remember three numbers
1. **$183,343**: Houston's collected revenue, #1 of 4.
2. **74%**: the share of the gap to Houston that comes from revenue per trip.
3. **22 vs 14 km**: average trip, Houston and LA vs New York and Chicago, all on one price list.
