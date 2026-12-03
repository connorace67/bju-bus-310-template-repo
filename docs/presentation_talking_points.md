# BUS 310 Final Presentation: Talking Points
**Connor Hairgrove | RideShare City Revenue | 3 to 5 minutes, presented with the GitHub repo**

> **Central question:** Which of the four cities generates the most collected revenue from completed trips, and how much of the gap between cities comes from completed-trip volume versus average collected revenue per trip?

Every number below comes from `data/console_report.txt`, `data/results.json` or `data/verification.md`, and each one survived the Devil's Advocate review (`docs/devils_advocate/devils_advocate_report.md`).

---

## 1. Run of show (target 4:00, plus a 1:00 buffer)

| # | Section | Time | Running | Chart to show | Key number |
|---|---|---:|---:|---|---|
| 1 | Hook | 0:10 | 0:10 | `01_revenue_by_city.png` | $183,343 |
| 2 | Question & why it matters | 0:15 | 0:25 | `01_revenue_by_city.png` | 4 cities, 16,827 completed trips |
| 3 | Data & method | 0:30 | 0:55 | GitHub repo (`queries/`, `analysis/`) | 52 / 52 checks pass |
| 4 | Finding 1: who wins, volume vs per-trip | 0:35 | 1:30 | `02_gap_decomposition.png` | 74% of the gap is $ per trip |
| 5 | Finding 2: why (trip length, one formula, model) | 0:40 | 2:10 | `08_revenue_by_distance_band.png` then `04_city_coefficients_by_model.png` | R² 0.07 to 0.81 to 0.90 |
| 6 | What didn't matter | 0:15 | 2:25 | `06_failure_and_cancellation_rates.png` | Cramér's V under 0.02 |
| 7 | How we stress-tested it | 0:25 | 2:50 | `07_residuals_model_b_vs_c.png` | Test R² 0.906 |
| 8 | Recommendation | 0:25 | 3:15 | `03_distance_vs_revenue_per_trip.png` | 22 km vs 14 km |
| 9 | Stewardship / worldview | 0:20 | 3:35 | (no chart; title slide or plain text) | 0 fare mismatches in 20,000 |
| 10 | Limitations | 0:15 | 3:50 | (text slide) | 30 months, gross fares |
| 11 | Close | 0:10 | 4:00 | `01_revenue_by_city.png` | Houston, $183K, trip length |
| | **Buffer** | **1:00** | **5:00** | Use for Q&A or if a section runs long | |

**If you're running long:** cut Section 7 down to one sentence ("an independent AI reviewer attacked the numbers and I fixed what it found") and drop chart 07.

---

## 2. Speaker script

> Format: **[SHOW: file]** = put that chart on screen. The **bold number** is the one number to land in that section. Pause after you say it.

### 1. Hook (0:10)
**[SHOW: 01_revenue_by_city.png]**

Four cities. One price list. And one city brought in **$183,343**, which is 31% of everything collected.
That city is Houston. The interesting part is *why*.

### 2. Question & why it matters (0:15)

My question: which city brings in the most collected revenue from completed trips, and how much of the gap comes from *more trips* versus *more dollars per trip*?
That matters because the two answers lead to different decisions. Volume is a driver-supply problem. Dollars per trip is a trip-mix problem.
Population: **16,827 completed trips** across Chicago, Houston, Los Angeles and New York, January 2022 to June 2024.

### 3. Data & method (0:30)
**[SHOW: GitHub repo, `queries/` and `analysis/` folders]**

The whole workflow is in this repo. It replaces the KNIME workflow with code you can re-run.
- Eight SQL files read the database **read-only**. Nothing in the source data was changed.
- Every statistic (the regression, the t-tests on coefficients and the chi-squares) is **hand-coded** in `stats_by_hand.py`. No stats package did the math.
- A separate script re-computed the headline numbers a different way. **52 out of 52 checks pass.** I also checked three by hand: Houston's revenue, a regression coefficient, and one chi-square expected count.
- I used AI and I disclose it. Every prompt is logged in `docs/agent_prompts.md`.

### 4. Finding 1: who wins and why the gap exists (0:35)
**[SHOW: 02_gap_decomposition.png]**

Houston first at $183K, then LA at $154K, New York at $137K and Chicago at $113K.
I split each city's gap to Houston into two exact pieces: fewer trips, and fewer dollars per trip. The pieces add up to the penny.
Across the three trailing cities, the combined gap is $146,636. **74% of it, $109,018, is lower dollars per trip.** Only 26% is fewer trips.
Look at New York. It has *more* trips than Houston, 4,836 to 4,432, and still trails by $46K, because it collects $28.33 a trip against Houston's $41.37.
LA is the opposite. It earns the most per trip and trails only because it has fewer trips.

### 5. Finding 2: why per-trip revenue differs (0:40)
**[SHOW: 08_revenue_by_distance_band.png]**

The obvious guess is that some cities charge more. They don't.
Every one of the 20,000 trips follows one formula: $2.50 plus $1.10 a kilometer plus 20 cents a minute, times surge. **Zero mismatches.** Same price list everywhere.
This chart shows it. Hold trip length constant and the four city lines sit on top of each other.
What differs is trip length. Houston and LA trips average about 22 km. Chicago and New York average about 14.

**[SHOW: 04_city_coefficients_by_model.png]**

The regression shows the same thing.
- Model A, city only: R² of **0.07**. Houston and LA look $13 to $15 a trip richer than Chicago.
- Model B adds distance and surge: R² jumps to **0.81**, and those city premiums drop to under a dollar.
- Model C adds distance times surge, because surge multiplies the whole fare: R² **0.90**.
The "city premium" was trip length all along.

### 6. What didn't matter (0:15)
**[SHOW: 06_failure_and_cancellation_rates.png]**

I also tested whether payment failures or cancellations differ by city. Two chi-square tests.
Neither is significant at 0.05, and the effect sizes are tiny: **Cramér's V under 0.02** for both.
So collection problems are the same everywhere. They don't explain the gap.

### 7. How we stress-tested it (0:25)
**[SHOW: 07_residuals_model_b_vs_c.png]**

I ran this like a production team of five AI agents, each with one job: one built the pipeline, one explained the code, one wrote this talk, and one published to GitHub. The key one was the Devil's Advocate. It worked blind, without seeing the pipeline, and its job was to break my numbers. A verification script then refereed both.
It caught real problems. My first story said New York and Chicago "charge more per kilometer." That was wrong; it's the same formula. It also showed the straight-line model curved, which is why Model C exists. This chart shows that curve going flat.
Final model on trips it never saw: **test R² of 0.906**, typical error about $8.

### 8. Recommendation (0:25)
**[SHOW: 03_distance_vs_revenue_per_trip.png]**

Three decisions:
1. **New York and Chicago:** the lever isn't price, it's trip mix. Their trips average **14 km against 22 km** in Houston and LA. Go after longer trips, like airport runs, and keep growing volume through driver supply.
2. **Houston and LA:** protect volume. Trip counts track active drivers almost one-for-one (r = 0.97, about 46 to 49 trips per active driver in every city). Losing drivers means losing trips.
3. **Any pricing change gets tested first, not assumed.** The data shows one formula, not a pricing advantage.

### 9. Stewardship / worldview (0:20)

The Parable of the Talents, Matthew 25, is about putting resources where they bear fruit. That's what this analysis does: it shows where the next dollar of effort actually pays.
And Proverbs 11:1 says a false balance is an abomination to the Lord. It was good to find **one transparent fare formula** with zero mismatches. Riders in every city pay by the same rule.
Behind every trip is a driver earning a living, so growth should come from more good trips for them, not from squeezing them.

### 10. Limitations (0:15)

Three honest limits:
- This is **gross fares collected, not profit**. There's no driver-pay or cost data.
- Distance is a **proxy for the upfront route estimate**, not a number we know for certain at booking.
- It covers a **30-month window**, and volume *associates* with driver supply. I haven't proven demand.

### 11. Close (0:10)
**[SHOW: 01_revenue_by_city.png]**

**Houston collects the most, $183K, and about three-quarters of the other cities' combined gap to it comes from lower dollars per trip, driven by shorter trips, not by different prices.**

---

## 3. If you only remember 3 numbers

> | | Number | What it means |
> |---|---|---|
> | **1** | **$183,343** | Houston's collected revenue: #1 of 4, 31.2% of the total |
> | **2** | **74%** | Share of the $146,636 combined gap to Houston that comes from lower $ per trip ($109,018). Only 26% is fewer trips. |
> | **3** | **22 km vs 14 km** | Average trip length in Houston/LA vs Chicago/NY, under **one fare formula** (0 mismatches in 20,000 trips). Trip length, not price, drives per-trip revenue. |

---

## 4. Q&A prep

**1. "Isn't distance only known after the trip?"**
Fair point. That's why I call it a proxy for the upfront route estimate: it tracks the straight-line pickup-to-dropoff distance at r = 0.94, and apps quote a route at booking. I left out duration and anything else recorded after the trip, and I treat Model C as an explanatory model, not a booking-time pricing tool.

**2. "Why report p-values when you have the full population?"**
I treat the 30 months as one run of an ongoing process, so p-values answer "could this be trip-to-trip noise?" With almost 17,000 trips, though, everything big is significant, so I lead with effect sizes: dollars, R² and Cramér's V.

**3. "Why not logistic regression?"**
The outcome is dollars per trip, which is continuous, so linear regression fits. Logistic would fit a yes/no outcome like "was it cancelled," and for those I used chi-square tests, which showed no meaningful city difference (V under 0.02).

**4. "Why is Model C better than Model B?"**
Surge multiplies the whole fare, so the true relationship isn't a straight line, and Model B's residuals curve. Adding distance × surge raises R² from 0.81 to 0.90, cuts error from $11.62 to $8.33, and gives the best result on unseen trips (test R² 0.906).

**5. "Why didn't you use KNIME?"**
The Python and SQL pipeline does the same job as a KNIME workflow, but anyone can re-run it with one command and see every step in the repo. It also let me hand-code the statistics instead of relying on a black box node.

**6. "How do we know the AI didn't make up numbers?"**
Three layers. A verification script re-computed every headline number a different way (52 of 52 pass). An independent Devil's Advocate agent recomputed the results blind. And I checked three by hand: Houston's $183,343.31, Houston's Model A coefficient of $41.37 minus $28.33 = $13.04, and the expected count of 4,432 × 468 / 16,827 = 123.26.

**7. "Does Houston make the most profit?"**
I can't say. The data is gross fares the rider paid, and there's no table for driver pay, commissions or costs. Houston leads on collected revenue, and that's all I claim.

**8. "What would you do with more data?"**
I'd add driver pay and costs so I could measure profit, plus booking-time route estimates and rider demand signals like app opens or unmet requests. Then I could test whether adding drivers actually *causes* more trips, ideally with a controlled pilot in one city.

---

## 5. Suggested slide outline (one slide per section)

| # | Slide title | Visual | One takeaway |
|---|---|---|---|
| 1 | Houston collects the most | `01_revenue_by_city.png` | $183,343, 31% of all collected revenue |
| 2 | The question | Text: question plus "volume vs $/trip" | The two answers lead to different decisions |
| 3 | A reproducible, verified pipeline | Repo screenshot: `queries/` → `analysis/` → `data/` | Read-only SQL, hand-coded stats, 52/52 checks, prompts disclosed |
| 4 | The gap is mostly $ per trip | `02_gap_decomposition.png` | 74% per trip, 26% volume; NY has more trips and still trails |
| 5 | Same price, different trip length | `08_revenue_by_distance_band.png` | One fare formula; at equal distance every city earns the same |
| 6 | The city premium disappears | `04_city_coefficients_by_model.png` | R² 0.07 → 0.81 → 0.90; premiums go from $13–15 to under $1 |
| 7 | What didn't matter | `06_failure_and_cancellation_rates.png` | Failures and cancellations don't differ by city (V < 0.02) |
| 8 | We tried to break it | `07_residuals_model_b_vs_c.png` (+ `05_predicted_vs_actual_test.png` optional) | Blind Devil's Advocate review; Model C test R² 0.906 |
| 9 | What to do | `03_distance_vs_revenue_per_trip.png` | NY/Chicago: longer trips plus driver supply; Houston/LA: protect drivers; test any pricing change |
| 10 | Stewardship | Text: Matthew 25:14–30, Proverbs 11:1 | Invest where it bears fruit; one honest price for everyone |
| 11 | Limits | Text: three bullets | Gross fares, not profit; distance is a proxy; 30 months; association, not cause |
| 12 | The answer | `01_revenue_by_city.png` | Houston wins, and trip length explains most of the gap |
