# Final Presentation: Talking Points (3–5 minutes)

**Deck:** [`BUS310_Final_Presentation.pptx`](BUS310_Final_Presentation.pptx): the 9 slides you present. **Backup:** [`BUS310_Appendix_Data_Tables.pptx`](BUS310_Appendix_Data_Tables.pptx): 12 slides holding every data table and chart (A1–A11), for Q&A and the grader. Every chart and table in both files is native PowerPoint and editable, and the talking points are in each slide's speaker notes.

**The one sentence to land:** Houston collects the most, $183,343, and 74% of the other cities' gap to it is lower revenue per trip. That gap comes from shorter trips, not different prices.

## Who's in the room and what each person needs

| Audience | What they want | Give them | Slides |
|---|---|---|---|
| **Executives** | Outcomes and decisions, not model details | The answer, three decisions, what *not* to spend on | 2, 3, 9 |
| **Data leader** | Rigor: how we reached the answer | Model ladder A→B→C, leakage rules, holdout test, blind recompute, baseline reproduced | 5, 6, appendix |
| **Partner** | Tactical next steps | 90-day plan with owners and measures, plus what one active driver is worth | 4, 7 |

## Run of show (5:00)

| Time | Slide | Lead with | Number to land |
|---|---|---|---|
| 0:00–0:20 | 1 · Title | "Four cities, one price list, one clear winner." | $183,343 |
| 0:20–0:57 | 2 · The answer | **Executives**: the three decisions | 74% of the gap is $ per trip |
| 0:57–1:25 | 3 · Where the gap comes from | New York runs the most trips but ranks third | NY −$60,422 per-trip effect |
| 1:25–2:02 | 4 · Why | **Partner**: same price list, different trip mix | 22 vs 14 km; 45% of Chicago trips under 10 km |
| 2:02–2:47 | 5 · How we know | **Data leader**: the city premium disappears | R² 0.07 → 0.81 → 0.90; test R² 0.906 |
| 2:47–3:30 | 6 · Rigor | What we ruled out and how we checked | Cramér's V < 0.02; 52/52 checks |
| 3:30–4:12 | 7 · Next steps | **Partner**: 90-day plan | ~$1,950 per active driver (Houston/LA) |
| 4:12–4:37 | 8 · Stewardship | Invest where it bears fruit; one honest balance | 0 fare mismatches |
| 4:37–5:00 | 9 · Close | Restate the decision, then open Q&A | — |

The script is about 680 words. At a steady 140 words a minute it runs about 4:50, which leaves a few seconds for pauses.

## Script by slide

**1 · Title (20 sec)**
"Four cities, one price list. Houston brought in $183,343, 31% of everything we collected. The reason isn't price. It's trip length. I'll give the decision first, then how we know, then what we do in the next 90 days."

**2 · The answer (37 sec): executives**
- "Bottom line: 74% of the $146,636 gap between Houston and the other three cities is lower revenue per trip. Only 26% is fewer trips."
- "Three decisions. One: in New York and Chicago, grow revenue per trip by winning longer trips, like airport and cross-town rides, not by raising prices. Two: in Houston and LA, protect volume by keeping drivers. Trips track active drivers almost one for one. Three: don't fund city-specific payment or cancellation fixes, because those rates are the same everywhere."

**3 · Where the gap comes from (28 sec)**
- "New York runs *more* trips than Houston, 4,836 to 4,432, and still trails by $46,000. It collects $28.33 a trip against Houston's $41.37."
- "LA is the mirror image: the highest revenue per trip, $42.93, but the fewest trips."
- "The split is exact: the volume part plus the per-trip part equals the gap to the penny."

**4 · Why (37 sec): partner**
- "The obvious guess is that some cities charge more. They don't. All 20,000 trips follow one formula: $2.50 plus $1.10 a kilometer plus 20 cents a minute, times surge. Zero mismatches."
- "Hold trip length constant and the four city lines sit on top of each other."
- "What differs is the mix. About 45% of Chicago trips and 41% of New York trips are under 10 km, against 25% in Houston and 11% in LA. **The lever is trip mix, not price.**"

**5 · How we know (45 sec): data leader**
- "Model A, city only: R² of 0.066, and Houston and LA look $13 to $15 a trip richer than Chicago."
- "Model B adds distance and surge: R² jumps to 0.811, and those premiums collapse to under a dollar."
- "Model C adds distance times surge, because surge multiplies the whole fare: R² of 0.903, and **0.906 on 3,365 trips the model never saw**, a typical error of about $8."
- "Every predictor is known when the ride is requested. Fare, duration and payment status are excluded as leakage. OLS is solved by hand from the normal equations, with HC3 robust standard errors."

**6 · Rigor (43 sec): data leader**
- "We ruled out payment failures and cancellations: 2.5–2.9% and 14–16% in every city, with Cramér's V under 0.02. Since this is the full population, I lead with effect sizes, not p-values."
- "We reproduced the instructor's baseline first: 16,827 trips, $35.93 mean fare, $26.44 SD. 52 of 52 automated checks pass, and a blind Devil's Advocate agent recomputed everything without seeing my pipeline. It caught my first wrong story, that New York and Chicago charge more."
- "Limits: this is gross revenue, not profit. Distance stands in for the upfront route estimate. The data covers 30 months."

**7 · Next steps (42 sec): partner**
- "Days 1–30: pilot airport and cross-town promotions in New York and Chicago, and start a driver retention and onboarding push in Houston and LA."
- "Days 31–60: read the pilot against matched control zones and scale what works. Keep one price list, and A/B test any price change."
- "Days 61–90: add driver-pay and cost data so the next review is about profit."
- "Why drivers matter: over the 30 months, each active driver brought in about $1,950 in Houston and LA and about $1,400 in New York and Chicago."

**8 · Stewardship (25 sec)**
"The Parable of the Talents is about putting resources where they bear fruit, and that's what this analysis does. Proverbs 11:1 calls for an honest balance, and we found one transparent fare formula for every rider. Behind every trip is a driver earning a living, so growth should come from more good trips for them."

**9 · Close (23 sec)**
"Houston wins on longer trips, not higher prices. Grow trip length in New York and Chicago, protect driver supply in Houston and LA, and keep one price list. Happy to take questions. Every table is in the appendix file."

## Pacing for 5 minutes
- **Speed:** about 140 words a minute. Pause after each bolded number; that's what people remember.
- **Checkpoints:** be on slide 4 by 1:30, slide 6 by 2:50 and slide 8 by 4:15.
- **Running long?** Cut in this order:
  1. The LA sentence on slide 3 (saves about 8 seconds).
  2. The leakage sentence on slide 5 (about 10 seconds). Save it for Q&A.
  3. The driver-value sentence on slide 7 (about 10 seconds). It's on the slide anyway.
- **Running short?** On slide 4, add: "A 20–25 km trip earns about $43–45 in every city."
- **Never cut:** the three decisions on slide 2, the R² ladder on slide 5, and the close.

## Q&A by audience

**Executives**
- *"Which city should get more investment?"* Revenue isn't profit, so we can't rank by margin yet. For revenue, the cheapest growth is trip mix in New York and Chicago and driver retention in Houston and LA.
- *"Should we raise prices in New York and Chicago?"* No. Prices are already identical, and the gap is trip length. Any price change should be A/B tested first.
- *"How big is the opportunity?"* New York's per-trip gap to Houston is $60,422 over 30 months. Closing even part of it through longer trips moves New York toward second place.

**Data leader**
- *"Isn't distance only known after the trip?"* We treat it as the upfront route estimate. It correlates 0.94 with straight-line pickup-to-dropoff distance and is recorded on cancelled trips too. Duration *is* excluded as leakage. It would push R² to about 1.0.
- *"Why do LA and New York keep small effects in Model C?"* +$0.77 and +$0.49, most likely from minutes per km. Duration is in the fare but deliberately left out of the model. These are not price differences.
- *"Why p-values on a full population?"* We lead with effect sizes (dollars, R², Cramér's V) and treat p-values as secondary.
- *"How do we know the AI didn't make up numbers?"* We reproduced the instructor baseline, passed 52/52 checks, matched 25/25 planning numbers, rebuilt three headline numbers with plain loops, and ran a blind recompute. Every prompt is logged in `docs/`.
- *"Why linear and not logistic?"* The outcome, revenue per trip, is a number. The yes/no outcomes (payment failure, cancellation) showed negligible city differences.

**Partner**
- *"What exactly do we pilot?"* Airport and cross-town promotions in New York and Chicago zones. Measure average km per trip and $ per trip against matched control zones for 60 days.
- *"Who owns what?"* The owners in the table are suggested roles. We'll confirm them with your team.
- *"What does a lost driver cost?"* About $1,950 in collected revenue over 30 months in Houston and LA, and about $1,400 in New York and Chicago. That's 46–49 trips each.
- *"Do we need city-specific payment or cancellation fixes?"* No. Both rates are the same in every city, so handle them platform-wide.

## If you only remember three numbers
1. **$183,343**: Houston's collected revenue, #1 of 4.
2. **74%**: the share of the gap to Houston that comes from revenue per trip.
3. **22 vs 14 km**: average trip, Houston and LA vs New York and Chicago, all on one price list.
