# Code Walkthrough: RideShare City Revenue Analysis

**BUS 310 Business Intelligence & Statistics, Final Project. Connor Hairgrove**

*A plain-English tour of every SQL file and Python file in this project, in the order they run. It is written for business students and instructors, not programmers.*

---

## What this code does

1. It reads the RideShare database **without changing it** and asks one question: *which of the four cities collects the most revenue from completed trips, and is that gap caused by more trips (volume) or more dollars per trip?*
2. It answers with descriptive tables, a hand-built linear regression, and two hand-built chi-square tests. Every formula is typed out in our own code, not called from a statistics library.
3. It saves every number and chart to `data/`. A separate script, `verify.py`, then re-calculates the headline numbers a different way to prove they are right (**52 / 52 checks PASS**).

### The pipeline (the GitHub version of a KNIME workflow)

In KNIME you drag nodes onto a canvas and connect them with arrows. Here each **file** is a node, and the arrows are the order the code runs.

```mermaid
flowchart TD
    DB[("RideShare.db<br/>READ-ONLY")]
    SQL["queries/01 to queries/08<br/>8 SQL files of named queries"]
    AN["analysis.py<br/>runs each query, builds tables,<br/>revenue gap decomposition"]
    ST["stats_by_hand.py<br/>OLS regression, chi-square,<br/>p-values, all by hand"]
    CH["charts.py<br/>8 presentation charts"]
    OUT["data/<br/>results.json, CSV tables,<br/>charts, console report"]
    VER["verify.py<br/>52 independent checks<br/>(different SQL, SVD, scipy)"]

    DB --> SQL --> AN --> ST --> CH --> OUT --> VER
    DB -. "queried again, a different way" .-> VER
```

| KNIME node you may know | What plays that role here |
|---|---|
| DB Connector / DB Reader | `connect_readonly()` in `analysis.py` |
| DB Query Reader | the 8 files in `queries/` |
| Column Filter | the leakage guard in `queries/03` (columns we never select) |
| Partitioning (80/20) | the train/test split in `section_regression()` |
| Linear Regression Learner + Predictor | `ols()` and `predict()` in `stats_by_hand.py` |
| Numeric Scorer | `regression_metrics()` |
| Crosstab + Chi-Square | `chi_square_independence()` |
| Image Writer / Report | `charts.py` and `results.json` |

### Run order at a glance

| Step | Python function | SQL file it runs | What comes out |
|---|---|---|---|
| 0a | `section_population()` | 01, 06, 08, 07 | data-quality checks, one price list, drivers per city |
| 0b | `section_descriptive()` | 02 | revenue by city + volume vs per-trip split |
| 1 | `section_regression()` | 03 | Models A, B, C + 80/20 test |
| 2 | `section_chi_payment()` | 04 | chi-square #1: city x payment failure |
| 3 | `section_chi_cancel()` | 05 | chi-square #2: city x cancellation |
| 4 | `build_rates()` + `executive_summary()` | none | rates with 95% intervals, 7 headline findings |
| 5 | `main()` + `charts.py` | none | `data/` files and 8 charts |
| 6 | `verify.py` | its own separate SQL | `data/verification.md` |

The math engine, `stats_by_hand.py`, is called from steps 0a through 4. It is explained in the step where it is first used.

---

## Part 0: The plumbing in `analysis.py`

### `connect_readonly()`, `load_sql()` and `run()`

**What it does (one sentence):**
These three small helpers open the database in read-only mode, load the SQL from the `queries/` folder, and run each query.

**Why it matters for the business question:**
The assignment requires that we never change the database, and that the SQL a classmate re-runs is the *exact* SQL Python ran.

**How it works, step by step:**
1. `connect_readonly()` opens the file with SQLite's `mode=ro` (read-only) setting.
2. It then turns on `PRAGMA query_only = ON`. This is a second lock. Even a mistaken `DELETE` would be refused.
3. `load_sql()` reads a `.sql` file and splits it wherever it sees a `-- name:` marker. Each piece becomes one named query, for example `city_revenue`.
4. `run()` sends a query to the database and returns the rows as a list of dictionaries (column name to value).

**Key result it produces:**
The database is never modified. All 8 SQL files can be pasted into DB Browser for SQLite and give the same answers.

**"Say it in one breath":**
"Python opens the database with two read-only locks and runs the very same SQL files you can open and re-run yourself."

---

## Part 1: Step 0a, checking the data before trusting it

### `queries/01_population_checks.sql`

**What it does (one sentence):**
Eight small queries confirm which trips count, that every completed trip has exactly one payment, and that no key data is missing.

**Why it matters for the business question:**
If a completed trip had two payment rows, a join would count its revenue twice. If cities overlapped, "revenue by city" would be blurry. We check before we calculate.

**How it works, step by step:**
1. `trip_status_counts` counts trips by status. Only **completed** trips are in the revenue population.
2. `payments_per_completed_trip` uses a LEFT JOIN, which keeps trips even if they have no payment, to see if any completed trip is missing a payment.
3. `payments_on_non_completed_trips` confirms cancelled and in-progress trips have **no** payments.
4. `payment_status_completed` counts success, failed and refunded payments, and checks the payment amount equals the trip's `total_fare`.
5. `cancellation_rows_match` confirms each cancelled trip has one row in the `cancellations` table.
6. `location_integrity` checks every pickup has a known city and no trip crosses city lines.
7. `predictor_nulls` checks that distance and surge are never blank.
8. `date_range` reports the first and last request dates.

**Key result it produces:**

| Check | Result |
|---|---|
| Trips by status | completed **16,827**, cancelled 2,966, in_progress 207 (total 20,000) |
| Completed trips with exactly one payment | 16,827 of 16,827 (0 missing) |
| Payments on non-completed trips | 0 |
| Payment outcomes | success 16,359 ($586,737.58); failed 325 ($12,314.85); refunded 143 ($5,537.49) |
| Payment amount different from total_fare | 0 in every group |
| Cross-city trips | 0; 4 cities |
| Missing distance or surge | 0 |
| Surge range | 1.0 to 3.0 |
| Dates covered | 2022-01-01 to 2024-06-29 |

Rule we set: only a **success** payment counts as collected revenue. Failed and refunded payments count as **$0** (we assume refunds are full refunds).

**"Say it in one breath":**
"Before any statistics, we proved there are 16,827 completed trips, each with exactly one payment, no missing data and no trips that cross city lines."

---

### `queries/06_fare_formula_check.sql`

**What it does (one sentence):**
It tests whether every trip in every city is priced by the same formula.

**Why it matters for the business question:**
If one city charged more per kilometre, that would explain a revenue-per-trip gap. If all cities share one price list, the gap must come from *what kind* of trips people take.

**How it works, step by step:**
1. The formula being tested is:
   `base_fare = 2.50 + 1.10 x distance_km + 0.20 x duration_mins`
   `total_fare = base_fare x surge_multiplier`
2. For every trip, SQL computes the formula and subtracts the real fare.
3. If the difference is more than about one cent, that trip is a "mismatch."
4. It also reports the largest error found in each city.
5. Made-up example to show the formula: a 10 km, 20 minute trip at surge 1.5 has base = 2.50 + 11.00 + 4.00 = $17.50, and total = $17.50 x 1.5 = $26.25.

**Key result it produces:**
**20,000 trips checked, 0 mismatches.** Largest error is $0.005, which is just rounding to the cent. Trips checked per city: Chicago 4,693, Houston 5,329, Los Angeles 4,284, New York 5,694.

**"Say it in one breath":**
"All four cities use one identical price formula, so no city is simply charging more."

---

### `queries/08_route_distance_check.sql` (with `haversine_km()` and `pearson_r()`)

**What it does (one sentence):**
It pulls each trip's pickup and dropoff map coordinates so Python can check that `distance_km` behaves like an up-front route estimate.

**Why it matters for the business question:**
We use distance to predict revenue. That is only fair if distance is known *when the ride is requested*, not measured afterward. Otherwise it would be "leakage" (see the leakage section).

**How it works, step by step:**
1. SQL returns, for all 20,000 trips, the quoted `distance_km` plus pickup and dropoff latitude and longitude.
2. `haversine_km()` calculates the straight-line ("as the crow flies") distance between pickup and dropoff on a round Earth (radius 6,371 km).
3. `pearson_r()` measures how closely the two distances move together. The formula is r = sum of (x minus its average) x (y minus its average), divided by the square root of (sum of squared x gaps x sum of squared y gaps). r = 1 means a perfect straight-line match. r = 0 means no relationship.
4. Extra evidence from `queries/01`: cancelled trips, which never happened, still carry a distance (average 17.99 km, almost the same as 18.02 km for completed trips). So distance must be quoted at request time.

**Key result it produces:**
r = **0.942** across 20,000 trips.

**"Say it in one breath":**
"The quoted distance lines up with the map distance at r = 0.94, and even cancelled trips have one, so it is known before the ride and is a fair predictor."

---

### `queries/07_drivers_by_city.sql`

**What it does (one sentence):**
It counts drivers in each city and how many trips each driver completed.

**Why it matters for the business question:**
It explains the **volume** side of the gap. If trips simply follow the number of drivers, the volume gap is a fleet-size (supply) story.

**How it works, step by step:**
1. The `served` part counts *active* drivers: distinct drivers who completed at least one trip from that city.
2. The `registered` part counts driver accounts by the driver's home city (`users.city`). Only counts are read. No names, e-mails or phone numbers.
3. The final SELECT joins the two and divides completed trips by drivers.
4. A second query, `drivers_serving_multiple_cities`, checks that no driver works in two cities.
5. Python then computes `pearson_r()` between active drivers and completed trips across the 4 cities.

**Key result it produces:**

| City | Registered | Active | Completed trips | Trips per active driver |
|---|---:|---:|---:|---:|
| New York | 109 | 98 | 4,836 | 49.4 |
| Houston | 110 | 94 | 4,432 | 47.1 |
| Chicago | 91 | 81 | 3,979 | 49.1 |
| Los Angeles | 90 | 78 | 3,580 | 45.9 |

0 drivers work in more than one city. Correlation between active drivers and completed trips: r = **0.973**.

**"Say it in one breath":**
"Every driver completes about 46 to 49 trips, so a city with more drivers simply gets more trips."

---

### `section_population()` in `analysis.py`

**What it does (one sentence):**
It runs SQL files 01, 06, 08 and 07, prints the results, and stores them for later.

**Why it matters for the business question:**
It is the "quality gate." Nothing later is trusted until these checks pass.

**How it works, step by step:**
1. Runs every named query in `01_population_checks.sql` and prints the key counts.
2. Runs `06`, adds up mismatches across cities, and prints the largest error.
3. Runs `08`, computes map distances and their correlation with `distance_km`.
4. Runs `07`, prints the driver table, and computes the drivers-vs-trips correlation.
5. Prints a one-line "What this section did" summary, a teaching line that appears after every section.

**Key result it produces:**
16,827 completed trips, 0 fare mismatches, route r = 0.942, drivers r = 0.973.

**"Say it in one breath":**
"Step zero checks the population, the price list, the distance column and the driver supply before we run a single test."

---

## Part 2: Step 0b, the descriptive answer

### `queries/02_city_revenue.sql`

**What it does (one sentence):**
It builds one row per city with completed trips, collected revenue, average revenue per trip, average distance and average surge, plus a second table by 5 km distance band.

**Why it matters for the business question:**
This is the direct answer to "which city collects the most?" The distance-band table shows *why*.

**How it works, step by step:**
1. Join `trips` to `locations`, which gives the pickup city, and to `payments`.
2. Keep only `status = 'completed'`.
3. Collected revenue uses `CASE WHEN payment status = 'success' THEN amount ELSE 0`. Failed and refunded trips add $0.
4. `GROUP BY city` adds everything up per city.
5. The second query, `revenue_by_distance_band`, puts trips into 5 km buckets (0-5, 5-10, ... 40+) and averages revenue per trip within each bucket and city.

**Key result it produces:**

| City | Completed trips | Collected revenue | Share | Avg $ per trip | Avg km | Avg surge |
|---|---:|---:|---:|---:|---:|---:|
| **Houston** | 4,432 | **$183,343.31** | 31.2% | $41.37 | 22.25 | 1.250 |
| Los Angeles | 3,580 | $153,685.69 | 26.2% | $42.93 | 22.62 | 1.253 |
| New York | 4,836 | $136,999.77 | 23.3% | $28.33 | 13.85 | 1.271 |
| Chicago | 3,979 | $112,708.81 | 19.2% | $28.33 | 14.23 | 1.258 |
| **Total** | **16,827** | **$586,737.58** | | $34.87 | | |

Within the same distance band the cities earn about the same. Example, the 20-25 km band: Chicago $44.07, Houston $43.40, Los Angeles $43.56, New York $44.84. The cities differ in their *mix* of trips: Houston has 428 trips of 40+ km, Chicago has only 19. Chicago has 1,002 trips under 5 km, Los Angeles only 114.

**"Say it in one breath":**
"Houston collects the most, $183,343, and same-length trips earn about the same everywhere, so the difference is trip length, not price."

---

### `midpoint_decomposition()` in `stats_by_hand.py`

**What it does (one sentence):**
It splits any revenue gap between two cities into a **volume effect** (more or fewer trips) and a **per-trip effect** (more or fewer dollars per trip), with nothing left over.

**Why it matters for the business question:**
This is the "volume versus per-trip" half of our central question. It turns a vague gap into two dollar amounts.

**How it works, step by step:**
1. Revenue = Trips x Average dollars per trip. Write it as R = N x A.
2. **Volume effect** = (difference in trips) x (the *average* of the two cities' dollars per trip).
3. **Per-trip effect** = (difference in dollars per trip) x (the *average* of the two cities' trip counts).
4. Using the midpoint (the average of the two cities) means we never have to pick which factor to change first. The two effects add up to the gap *exactly*.
5. **Worked example, Chicago vs Houston:**
   - Chicago: N = 3,979, A = $28.33. Houston: N = 4,432, A = $41.37.
   - Volume effect = (3,979 - 4,432) x ($28.33 + $41.37) / 2 = -453 x $34.85 = **-$15,785.69**
   - Per-trip effect = ($28.33 - $41.37) x (3,979 + 4,432) / 2 = -$13.04 x 4,205.5 = **-$54,848.81**
   - Sum = -$70,634.50 = Chicago's revenue minus Houston's revenue. It matches to the cent.

**Key result it produces:** see the next section.

**"Say it in one breath":**
"Revenue is trips times dollars per trip, so we split each gap into a 'trips' part and a 'dollars per trip' part that add up exactly."

---

### `section_descriptive()` in `analysis.py`

**What it does (one sentence):**
It runs `queries/02`, ranks the cities, and applies the midpoint decomposition against the top city and against the 4-city average.

**Why it matters for the business question:**
It produces the headline: most of the gap to Houston is **dollars per trip**, not trip count.

**How it works, step by step:**
1. Runs both queries from `02_city_revenue.sql` and adds each city's share of total revenue.
2. Picks the top city (Houston).
3. For each other city, calls `midpoint_decomposition()` with exact averages (total divided by trips), not rounded ones, so the pieces add up to the cent.
4. Computes "shares": the effect divided by the gap. A share above 100% or below 0% means the two effects pull in **opposite** directions.
5. Repeats the split against an "average city" (4,206.75 trips x $34.87 = $146,684.39).

**Key result it produces:**

| City vs Houston | Revenue gap | Volume effect | Per-trip effect | What it means |
|---|---:|---:|---:|---|
| Los Angeles | -$29,657.62 | -$35,910.54 | +$6,252.92 | fewer trips, but *slightly more* $ per trip |
| New York | -$46,343.54 | +$14,078.84 | -$60,422.38 | *more* trips, but far less $ per trip |
| Chicago | -$70,634.50 | -$15,785.69 | -$54,848.81 | fewer trips and less $ per trip |
| **All three** | **-$146,635.66** | **-$37,617.39 (26%)** | **-$109,018.27 (74%)** | |

The largest leftover rounding error is 1.5e-11 dollars, which is effectively zero.

**"Say it in one breath":**
"Of the $146,636 the other cities trail Houston by, 74% is lower dollars per trip and only 26% is fewer trips."

---

## Part 3: Step 1, the regression model

### `queries/03_regression_dataset.sql`

**What it does (one sentence):**
It returns one row per completed trip with city, distance, surge and collected revenue. This is the modelling dataset.

**Why it matters for the business question:**
A regression lets us ask: "if two trips have the *same* distance and surge, does the city still matter?"

**How it works, step by step:**
1. Same joins and filter as `queries/02` (completed trips only).
2. The **target** (what we predict) is `collected_revenue`: the amount if the payment succeeded, else $0.
3. The **predictors** are city, `distance_km` and `surge_multiplier`. All three are known when the ride is requested.
4. **Leakage guard:** `total_fare`, `base_fare`, `duration_mins`, `started_at`, `completed_at` and payment status are deliberately left out.
5. `ORDER BY trip_id` fixes the row order, so the random 80/20 split gives the same result every time.

**Key result it produces:**
16,827 rows, one per completed trip.

**"Say it in one breath":**
"This query hands the model only facts known at booking time, and nothing that secretly contains the answer."

---

### `build_design()` in `analysis.py`

**What it does (one sentence):**
It builds the table of numbers (the "X matrix") that the regression uses, including 0/1 dummy columns for each city.

**Why it matters for the business question:**
A regression cannot read the word "Houston." City must be turned into numbers.

**How it works, step by step:**
1. Column 1 is all 1s. This is the **intercept** (the starting value).
2. **Chicago is the baseline.** It gets no column. Houston, Los Angeles and New York each get a **dummy column**: 1 if the trip is in that city, else 0.
3. So each city coefficient reads as "dollars per trip **compared with Chicago**."
4. Three model specs:
   - **Model A** = intercept + city dummies.
   - **Model B** = A + `distance_km` + `surge_multiplier`.
   - **Model C** = B + `distance_km x surge` (an **interaction** term).
5. Why add Model C? The price formula *multiplies* by surge. A 30 km trip at surge 2.0 gains much more than a 3 km trip at surge 2.0. A straight-line model cannot see that. The product column lets it.

**Key result it produces:**
A 16,827-row table with 4 columns (A), 6 columns (B) or 7 columns (C).

**"Say it in one breath":**
"We turn each city into a 0/1 switch, with Chicago as the comparison point, and add distance, surge and their product as numbers."

---

### `ols()` in `stats_by_hand.py`: fitting the line

**What it does (one sentence):**
It finds the coefficients that make the model's predictions as close as possible to the real revenue, using the textbook formula, and then computes every statistic in the output table.

**Why it matters for the business question:**
The coefficients show how many dollars each city, each kilometre and each surge point is worth.

**How it works, step by step:**
1. **Coefficients (OLS normal equations):** β = (XᵀX)⁻¹Xᵀy.
   In words: the formula picks the numbers that make the total of the squared prediction errors as small as possible. numpy is used *only* to do the matrix multiply and solve.
   **Worked example:** in Model A the intercept is **$28.3259**, exactly Chicago's average revenue per trip. The Houston coefficient is **$13.0422**, exactly Houston's average ($41.37) minus Chicago's ($28.33). With only city dummies, OLS reproduces the city averages.
2. **Residuals:** actual minus predicted, for each trip.
3. **R²** = 1 - SSE / SST. SSE is the leftover squared error. SST is the total squared variation around the average.
   **Worked example, Model B:** 1 - 2,271,350.5 / 11,995,425.7 = **0.8106**. The model explains about 81% of the trip-to-trip variation in revenue.
4. **Adjusted R²** adds a small penalty for every extra column, so adding junk columns cannot inflate it.
5. **RMSE** = square root of (SSE / n), the typical size of a prediction miss in dollars.
   **Worked example, Model B:** √(2,271,350.5 / 16,827) = √134.98 = **$11.62**.
6. **Standard error (SE):** how much a coefficient would wobble if the data were slightly different. Formula: s² = SSE / (n - k), then SE = square root of the diagonal of s²(XᵀX)⁻¹.
7. **t-statistic** = coefficient / SE. It asks: how many "wobbles" away from zero is this number?
   **Worked example, Model B, Los Angeles:** 0.6261 / 0.2770 = **2.26**.
8. **p-value:** the chance of a t this far from zero if the true effect were zero. We compute the area in both tails of the t curve with the **regularized incomplete beta function**: p = I_x(df/2, 1/2), where x = df / (df + t²). (See "The p-value engine" below.)
   **Worked example:** t = 2.26 with df = 16,821 gives p = **0.0238**.
9. **95% confidence interval** = coefficient ± t* x SE, where t* = 1.9601 (found by trial and error, called bisection).
   **Worked example:** 0.6261 ± 1.9601 x 0.2770 = **$0.083 to $1.169**.
10. **Overall F-test:** does the model as a whole beat "just guess the average"? Model B: F = 14,402.8, p < 0.0001.

**Key result it produces:**

| Model | R² | Adj R² | RMSE | Houston vs Chicago | Los Angeles vs Chicago | New York vs Chicago |
|---|---:|---:|---:|---:|---:|---:|
| A: city only | 0.0664 | 0.0663 | $25.80 | +$13.04 (p < 0.0001) | +$14.60 (p < 0.0001) | +$0.00 (p = 0.9953) |
| B: + distance + surge | 0.8106 | 0.8106 | $11.62 | -$0.23 (p = 0.3849) | +$0.63 (p = 0.0238) | +$0.32 (p = 0.2023) |
| C: + distance x surge | 0.9026 | 0.9025 | $8.33 | -$0.17 (p = 0.3615) | +$0.77 (p = 0.0001) | +$0.49 (p = 0.0060) |

Model B: each extra km adds **$1.69** (`distance_km` = 1.6854), and each +1.0 of surge adds **$27.50**.

Model C: the interaction coefficient is **1.3205**. The value of one kilometre is now 0.0168 + 1.3205 x surge. That is about $1.34 per km at surge 1.0 and about $2.66 per km at surge 2.0. Surge multiplies the value of distance, just like the real fare formula.

Illustration with real coefficients and chosen inputs: a 10 km Chicago trip at surge 1.0 is predicted at -30.2759 + 1.6854 x 10 + 27.5037 x 1 = **$14.08** by Model B.

**"Say it in one breath":**
"City alone explains only 7% of revenue, but once we know distance and surge we explain 81 to 90%, and the $13 to $15 city premiums shrink to under $1."

---

### HC3 robust standard errors (inside `ols()`)

**What it does (one sentence):**
It calculates a second, safer standard error for every coefficient that does not assume every trip's error is the same size.

**Why it matters for the business question:**
Surge multiplies the whole fare, so expensive trips have bigger misses than cheap ones (this is called *heteroskedasticity*). Ordinary SEs assume equal spread and can be too small, which would make a city look "significant" by mistake.

**How it works, step by step:**
1. **Leverage** h for each trip: how unusual that trip's inputs are. A 45 km trip at surge 3.0 has high leverage.
2. Each trip's squared error is inflated by 1 / (1 - h)². Unusual trips count a bit more.
3. These go into a "sandwich" formula: (XᵀX)⁻¹ · Xᵀ·Ω·X · (XᵀX)⁻¹. The bread is the same matrix as before, and the filling uses each trip's own error size.
4. Square root of the diagonal gives the HC3 SE. Then t and p are recomputed with it.

**Key result it produces:**
In Model B, the surge SE goes from 0.1687 (classical) to **0.3470** (HC3), about double. The city conclusions do not change: Houston HC3 p = 0.3654, Los Angeles 0.0208, New York 0.1651.

**"Say it in one breath":**
"Because surge makes big fares miss by more, we also used robust HC3 errors, and the city conclusions held up."

---

### `nested_f_test()` in `stats_by_hand.py`

**What it does (one sentence):**
It tests whether the bigger model explains significantly more than the smaller one.

**Why it matters for the business question:**
It proves that adding distance and surge (A to B), and then the interaction (B to C), is a real improvement and not luck.

**How it works, step by step:**
1. F = ((SSE_small - SSE_big) / number of extra columns) / (SSE_big / its degrees of freedom).
2. In words: how much error did the new columns remove, per column, compared with the leftover error per data point?
3. The p-value comes from the F distribution, again using the incomplete beta function.
4. **Worked example, A to B:** ((11,198,476.5 - 2,271,350.5) / 2) / (2,271,350.5 / 16,821) = 4,463,563 / 135.03 = **33,055.9**.

**Key result it produces:**
A to B: F(2, 16,821) = 33,055.9, p < 0.0001. B to C: F(1, 16,820) = 15,864.6, p < 0.0001.

**"Say it in one breath":**
"Each step up in the model removes far more error than chance could, so the extra columns earn their place."

---

### The p-value engine: `regularized_beta()`, `regularized_gamma_q()` and friends

**What it does (one sentence):**
These functions calculate the areas under the t, F and chi-square curves, and those areas *are* the p-values.

**Why it matters for the business question:**
The assignment forbids canned test functions, so we had to compute p-values from first principles.

**How it works, step by step:**
1. A p-value is the area in the tail of a probability curve beyond our test statistic.
2. There is no simple formula for that area. Mathematicians express it with two "special functions":
   - **Regularized incomplete beta** I_x(a, b), used for t and F.
   - **Regularized incomplete gamma** Q(a, x), used for chi-square.
3. We compute them with standard recipes from *Numerical Recipes*: a series (add up terms until they become tiny) or a continued fraction (a repeating fraction evaluated by "Lentz's method").
4. The wrappers:
   - `t_two_sided_p(t, df)` = I_x(df/2, 1/2), with x = df / (df + t²)
   - `f_sf(F, df1, df2)` = I_x(df2/2, df1/2), with x = df2 / (df2 + df1·F)
   - `chi2_sf(χ², df)` = Q(df/2, χ²/2)
5. `t_critical()` and `z_critical()` find the 95% cut-off values (1.9601 and 1.96) by bisection: guess, check, halve the search range, repeat.
6. When a t-stat is huge (like 198.92 for distance), the p-value is smaller than a computer can store and shows as 0. The report prints it as "< 0.0001".

**Key result it produces:**
Every p-value in this project. `verify.py` matched them to scipy within 1e-9.

**"Say it in one breath":**
"A p-value is a tail area under a curve, and we calculated those areas ourselves with the incomplete beta and gamma functions."

---

### `section_regression()`, the 80/20 test, and `regression_metrics()`

**What it does (one sentence):**
It fits Models A, B and C, compares them, and then tests them on trips the model has never seen.

**Why it matters for the business question:**
A model that only fits the data it learned from could be memorizing. Testing on hidden trips shows it really predicts.

**How it works, step by step:**
1. Runs `queries/03`, builds the three designs, calls `ols()` on each, and prints the tables.
2. Runs the two nested F-tests.
3. Prints how each city coefficient moves from A to B to C.
4. **Train/test split:** shuffles the trips with a fixed random seed (42), keeps 80% for training (13,462 trips) and hides 20% for testing (3,365 trips).
5. Fits each model on the training trips only, predicts the test trips, and scores them with `regression_metrics()`:
   - test **RMSE** = typical miss in dollars
   - test **MAE** = average absolute miss
   - test **R²** = 1 - SSE / SST on the test trips
6. A "naive" benchmark predicts every test trip as the training average.
7. The final model is the one with the best test R².

**Key result it produces:**

| Model | Train R² | Test R² | Test RMSE | Test MAE |
|---|---:|---:|---:|---:|
| Naive guess | | | $27.36 | |
| A | 0.0662 | 0.0659 | $26.43 | $18.59 |
| B | 0.8098 | 0.8135 | $11.81 | $6.71 |
| **C (final)** | 0.9016 | **0.9060** | **$8.38** | **$3.38** |

Train and test R² are almost the same, so there is no sign of over-fitting.

**"Say it in one breath":**
"On 3,365 trips it never saw, Model C predicts revenue within about $8, compared with $27 for a naive guess."

---

## Part 4: Steps 2 and 3, the chi-square tests

### `queries/04_payment_failure_by_city.sql`

**What it does (one sentence):**
It builds a 4 x 2 table of completed trips by city: payment succeeded versus failed or refunded.

**Why it matters for the business question:**
If one city lost many more payments, that "lost revenue" could explain part of its gap.

**How it works, step by step:**
1. Same joins as before, completed trips only.
2. `SUM(p.status = 'success')` counts successes. In SQLite a true/false test counts as 1 or 0, so SUM counts the trues.
3. Failed and refunded are combined because both collect $0.

**Key result it produces:**

| City | Success | Failed or refunded | Failure rate |
|---|---:|---:|---:|
| Chicago | 3,862 | 117 | 2.9% |
| Houston | 4,321 | 111 | 2.5% |
| Los Angeles | 3,475 | 105 | 2.9% |
| New York | 4,701 | 135 | 2.8% |
| **Total** | **16,359** | **468** | |

**"Say it in one breath":**
"About 3 out of every 100 completed trips in every city collect nothing, and this query counts them."

---

### `chi_square_independence()` in `stats_by_hand.py`

**What it does (one sentence):**
It tests whether an outcome (like payment failure) is independent of city, and measures how strong any link is.

**Why it matters for the business question:**
It tells us whether payment failures or cancellations are a *city* problem that could explain the revenue gap.

**How it works, step by step:**
1. **Expected count** for each cell = (row total x column total) / grand total. It is what we would see if city made no difference.
   **Worked example, Houston x failed:** 4,432 x 468 / 16,827 = **123.26**. Houston actually had **111**.
2. **Each cell's contribution** = (Observed - Expected)² / Expected.
   **Worked example:** (111 - 123.26)² / 123.26 = 150.4 / 123.26 = **1.22**. This is the biggest of the 8 cells.
3. **Chi-square** χ² = Σ(O - E)² / E, the sum of all 8 contributions = **1.9348**.
4. **Degrees of freedom** = (rows - 1) x (columns - 1) = 3 x 1 = 3.
5. **p-value** = Q(3/2, 1.9348/2), the incomplete gamma function = **0.5860**.
6. **Cramér's V** = √(χ² / (n x (smaller of rows, columns - 1))) = √(1.9348 / 16,827) = **0.0107**. V runs from 0 (no link) to 1 (perfect link). It does not grow just because n is big, so it is the "how much does it matter" number.
7. **Validity check:** every expected count should be at least 5. The smallest here is 99.57.

**Key result it produces:**
Payment failure vs city: χ² = 1.9348, df = 3, p = 0.5860, V = 0.0107. **Fail to reject H0.** Payment failure does not depend on city.

**"Say it in one breath":**
"We compared each city's real count with what we would expect if city did not matter, and the differences were tiny: p = 0.59 and Cramér's V = 0.01."

---

### `section_chi_payment()` in `analysis.py`

**What it does (one sentence):**
It runs `queries/04`, feeds the table into `chi_square_independence()`, and prints observed and expected counts side by side with a decision.

**Why it matters for the business question:**
It rules out payment failure as the reason some cities collect less.

**How it works, step by step:**
1. Builds the 4 x 2 table [success, failed or refunded] for each city.
2. States H0: "payment failure is independent of city."
3. Prints Observed (Expected) for each cell.
4. Compares p to α = 0.05 and prints REJECT or FAIL TO REJECT.

**Key result it produces:**

| City | Success, observed (expected) | Failed/refunded, observed (expected) |
|---|---:|---:|
| Chicago | 3,862 (3,868.33) | 117 (110.67) |
| Houston | 4,321 (4,308.74) | 111 (123.26) |
| Los Angeles | 3,475 (3,480.43) | 105 (99.57) |
| New York | 4,701 (4,701.50) | 135 (134.50) |

p = 0.5860, so we **fail to reject H0**.

**"Say it in one breath":**
"Payment failures are spread evenly across the four cities, so they do not explain the revenue gap."

---

### `queries/05_cancellation_by_city.sql`

**What it does (one sentence):**
It builds a 4 x 2 table of completed versus cancelled trips by city, plus a context table of who cancelled.

**Why it matters for the business question:**
If one city lost many more rides to cancellation, that would hurt its volume.

**How it works, step by step:**
1. Keeps trips with a final outcome: `completed` or `cancelled`.
2. Leaves out the 207 `in_progress` trips, because they have no outcome yet.
3. `cancellations_by_party` counts rider vs driver cancellations per city. This is for context only and is not part of the test.

**Key result it produces:**

| City | Completed | Cancelled | Cancel rate | Rider-cancelled | Driver-cancelled |
|---|---:|---:|---:|---:|---:|
| Chicago | 3,979 | 664 | 14.3% | 458 | 206 |
| Houston | 4,432 | 830 | 15.8% | 584 | 246 |
| Los Angeles | 3,580 | 660 | 15.6% | 443 | 217 |
| New York | 4,836 | 812 | 14.4% | 584 | 228 |

19,793 trips in total.

**"Say it in one breath":**
"About one ride in seven is cancelled in every city, mostly by riders."

---

### `section_chi_cancel()` in `analysis.py`

**What it does (one sentence):**
It runs the same hand-coded chi-square test on the cancellation table.

**Why it matters for the business question:**
It checks whether cancellations are a city-specific problem.

**How it works, step by step:**
1. Same steps as the payment test.
2. **Worked example, Houston x cancelled:** expected = 5,262 x 2,966 / 19,793 = **788.52**. Observed = 830. Contribution = (830 - 788.52)² / 788.52 = **2.18**, the biggest cell.
3. Sum of the 8 contributions: χ² = **7.0362**, df = 3.

**Key result it produces:**
χ² = 7.0362, df = 3, p = **0.0708**, Cramér's V = **0.0189**, smallest expected count 635.37. **Fail to reject H0** at α = 0.05. p is close to 0.05, but V = 0.019 shows the link is negligible either way.

**"Say it in one breath":**
"Cancellation rates differ by less than 1.5 percentage points between cities, which is not significant, p = 0.07, and tiny, V = 0.02."

---

## Part 5: Step 4, rates and the executive summary

### `build_rates()` with `wilson_ci()`

**What it does (one sentence):**
It turns each city's failure and cancellation counts into a percentage with a 95% confidence interval.

**Why it matters for the business question:**
Chart 6 shows these rates with their uncertainty, so the audience can *see* that the intervals overlap.

**How it works, step by step:**
1. Rate = count / total. Example: Houston payment failures = 111 / 4,432 = **2.50%**.
2. The **Wilson interval** shifts the centre slightly toward 50% and widens the interval in a balanced way. It works better than the textbook "±1.96 x SE" interval when a rate is small (about 3% here).
3. z = 1.96 is found by bisection with `z_critical()`.

**Key result it produces:**
Houston failure rate 2.50% (95% CI 2.08% to 3.01%). Chicago cancellation rate 14.30% (13.32% to 15.34%).

**"Say it in one breath":**
"Each rate comes with a 95% range, and the ranges for the four cities overlap."

---

### `executive_summary()` in `analysis.py`

**What it does (one sentence):**
It prints the seven headline findings with effect sizes first.

**Why it matters for the business question:**
This is the answer slide. We use every trip in the database (the full population), so the size of each effect matters more than its p-value.

**How it works, step by step:**
1. Pulls numbers from the results already computed. It does no new math.
2. Prints, in order: winner, gap split, fare formula, regression, test accuracy, chi-squares, driver supply.
3. Ends with a note on how to read p-values when you have the whole population (see the glossary).

**Key result it produces:**
1. Houston collects the most: $183,343 (31.2%), $29,658 ahead of Los Angeles.
2. Of the $146,636 shortfall of the other three cities, $109,018 (74%) is lower $ per trip and $37,617 (26%) is fewer trips.
3. One fare formula (0 mismatches). Houston and LA trips average about 22 km, Chicago and NY about 14 km.
4. R² goes from 0.066 (A) to 0.811 (B) to 0.903 (C). Each km is worth $1.69 (Model B).
5. Model C on unseen trips: test R² = 0.906, RMSE = $8.38 (naive guess: $27.36).
6. Payment failure: V = 0.011, p = 0.586. Cancellation: V = 0.019, p = 0.071. Both not significant.
7. Trips track active drivers (r = 0.973).

**"Say it in one breath":**
"Houston wins because its riders take longer trips under the same price list, and it has enough drivers to serve them; payment failures and cancellations are not the reason."

---

### `main()` and `to_jsonable()` in `analysis.py`

**What it does (one sentence):**
It runs every section in order and writes all results to `data/`.

**Why it matters for the business question:**
One command rebuilds every number, table and chart. Nothing is copied by hand.

**How it works, step by step:**
1. Reads the `--db`, `--out` and `--no-charts` options from the command line.
2. Opens the database read-only, runs Sections 0a, 0b, 1, 2 and 3, builds the rates, and closes the database.
3. Prints the executive summary.
4. Writes 11 CSV tables, for example `city_summary.csv`, `regression_coefficients.csv` and `chi2_payment_table.csv`.
5. `to_jsonable()` converts numpy numbers into plain numbers and drops large raw arrays, then saves `results.json`.
6. Calls `charts.make_all_charts()` unless `--no-charts` is given.

**Key result it produces:**
`data/results.json`, 11 CSVs, `console_report.txt` and 8 PNG charts.

**"Say it in one breath":**
"One command runs the whole analysis and saves every number and chart, so the slides can always be rebuilt."

---

## Part 6: Step 5, the charts

### `charts.py`

**What it does (one sentence):**
It draws 8 presentation-quality charts at 200 dpi from the results. It only draws and never computes a statistic.

**Why it matters for the business question:**
The audience understands a picture faster than a table.

**How it works, step by step:**
1. Each city keeps **one fixed colour in every chart** (Chicago blue, Houston orange, Los Angeles aqua, New York yellow). The palette was checked for colour-blind readability.
2. Every chart title states the finding. The subtitle says what is plotted. A source note sits at the bottom.
3. Scatter plots with all four cities are split into small panels, one per city, so the colours never have to be told apart on one canvas.
4. The distance-band chart hides cells with fewer than 30 trips (Chicago 40+ km, n = 19) because their averages are unstable.

| Chart | Title (the finding) |
|---|---|
| 01 | Houston collects the most revenue, $29.7K ahead of Los Angeles |
| 02 | Revenue per trip, not trip volume, drives most of the gap to Houston (waterfall) |
| 03 | Longer average trips mean more revenue per trip |
| 04 | Once distance and surge are controlled, city premiums almost disappear |
| 05 | Model C predicts unseen trips with test R² = 0.906 |
| 06 | Payment failures and cancellations look similar across cities |
| 07 | Adding the distance x surge interaction removes the curved residual pattern |
| 08 | A trip of the same length earns about the same in every city |

**Key result it produces:**
8 PNG files in `data/charts/`.

**"Say it in one breath":**
"Eight charts, one colour per city throughout, and each title tells you the takeaway."

---

## Part 7: Step 6, independent verification

### `verify.py`

**What it does (one sentence):**
It recalculates the headline numbers in a **different way** and compares them with `results.json`.

**Why it matters for the business question:**
The assignment requires us to confirm at least three numbers independently. A check that uses the same code twice proves nothing. Each check here uses different SQL, a different algorithm, or an outside library.

**How it works, step by step:**
1. **(a) Revenue, with different SQL.** Houston revenue is recomputed with nested sub-queries and no JOINs.
2. **(b) Regression, with a different algorithm.** Coefficients are recomputed with `np.linalg.lstsq`, which uses SVD instead of the normal equations. R² is recomputed as corr(y, ŷ)². SEs are checked with `scipy.stats.linregress`. p-values are checked with `scipy.stats.t`. HC3 is recomputed with a QR decomposition.
3. **(c) Chi-square, with an outside library.** `scipy.stats.chi2_contingency(correction=False)`.
4. **(d) One expected count, by hand**, pulling its three inputs with fresh SQL.
5. **(e) Extras.** Cramér's V, the nested F p-value, and that each decomposition adds up.
6. Each check passes if the difference is within a tight tolerance (usually 1e-9). The script prints PASS or FAIL and writes `data/verification.md`.

**Key result it produces:**
**52 / 52 checks PASS.**

**"Say it in one breath":**
"We re-did every headline number a second, independent way, and all 52 checks matched."

---

## Why we wrote the statistics by hand

| Rule | How we followed it |
|---|---|
| No canned t-test, chi-square or regression functions | Every test is typed out in `stats_by_hand.py`: OLS, SEs, t, p, CIs, F, HC3, chi-square, Cramér's V, Wilson CI, decomposition. |
| numpy only for matrix algebra | numpy multiplies and solves matrices (XᵀX, solve, inverse). It never runs a test. |
| p-values from first principles | Computed from the incomplete beta and incomplete gamma functions, coded from *Numerical Recipes*. |
| No `scipy`, `statsmodels` or `sklearn` in the analysis | `analysis.py` and `stats_by_hand.py` never import them. |
| scipy only as an outside referee | `scipy` appears **only** in `verify.py`, to check our answers. It is listed in `requirements.txt` with the comment "verification only." |

Why this is worth doing: you cannot explain a number you did not build. Writing out β = (XᵀX)⁻¹Xᵀy or Σ(O - E)²/E line by line shows exactly where every number comes from. That is what makes this material teachable.

---

## How the three numbers were double-checked

From `data/verification.md`, **52 / 52 checks PASS**.

| # | Headline number | Our analysis | Independent check | Method | Result |
|---|---|---:|---:|---|---|
| 1 | Houston total collected revenue | $183,343.31 | $183,343.31 | separate SQL (sub-queries, no JOIN) | **PASS** (diff 0) |
| 2 | Model B coefficient, `distance_km` | 1.68537 | 1.68537 | `np.linalg.lstsq` (SVD) | **PASS** (diff 2.3e-14) |
| 2 | Model B coefficient, `city_Los Angeles` | 0.62611 | 0.62611 | `np.linalg.lstsq` (SVD) | **PASS** (diff 3.5e-13) |
| 2 | Model B R² | 0.810649 | 0.810649 | corr(y, ŷ)² | **PASS** (diff 4.4e-16) |
| 2 | Model B HC3 SE, `surge_multiplier` | 0.347029 | 0.347029 | QR-based sandwich | **PASS** |
| 3 | Chi-square statistic, payment failure | 1.93484 | 1.93484 | `scipy.stats.chi2_contingency` | **PASS** (diff 2.2e-16) |
| 3 | Chi-square p, payment failure | 0.586039 | 0.586039 | `scipy.stats.chi2_contingency` | **PASS** (diff 1.1e-16) |
| + | Expected count, Houston x failed | 123.2648 | 4,432 x 468 / 16,827 = 123.2648 | **by hand** | **PASS** (diff 0) |
| + | Total collected revenue, 4 cities | $586,737.58 | $586,737.58 | correlated sub-query SQL | **PASS** |
| + | Chi-square, cancellation | 7.03621, p = 0.0707527 | same | `scipy.stats.chi2_contingency` | **PASS** |

Also passing: all 17 coefficients across Models A, B and C, all 6 Model B p-values, all 6 Model B HC3 SEs, the simple-regression slope and SEs against `scipy.stats.linregress`, Cramér's V, the nested F p-value, and all 4 decomposition sums.

A difference like "2.3e-14" means 0.000000000000023. That is computer rounding, not disagreement.

---

## Leakage: columns we deliberately did NOT use

**Leakage** means letting the model peek at the answer. A leaky model looks brilliant in class and fails in real life, because the "clue" is not available when you actually need the prediction.

| Column | Why it is excluded |
|---|---|
| `total_fare` | It *is* the answer. The payment amount equals `total_fare` on every completed trip (0 differences found in `queries/01`). Using it would give R² ≈ 1 and teach us nothing. |
| `base_fare` | The answer in disguise: `total_fare = base_fare x surge` exactly (`queries/06`). |
| `duration_mins` | Only known **after** the ride ends. It is also part of the fare formula, so it would leak the price. |
| `started_at`, `completed_at` | Timestamps recorded during or after the ride. They are not known at booking. |
| Payment `status` (as a predictor) | It decides whether revenue is $0, which is part of *how the target is defined*. You cannot know a payment will fail before the ride. |

What we **did** use, and why it is safe: city, `distance_km` and `surge_multiplier` are all known when the ride is requested. Distance is shown to be an up-front quote (r = 0.942 with map distance, and present on cancelled trips that never happened).

---

## Glossary

| Term | Plain-English meaning |
|---|---|
| **OLS (ordinary least squares)** | The standard way to fit a regression line: pick the coefficients that make the sum of squared prediction errors as small as possible. |
| **Coefficient** | How much the prediction changes when that input goes up by 1. Example: each extra km adds $1.69 (Model B). |
| **Intercept** | The prediction when every input is 0. In Model A it equals Chicago's average, $28.33. |
| **Baseline / dummy variable** | A dummy is a 0/1 column for a category ("is this trip in Houston?"). One category, the baseline (Chicago), gets no dummy. Every other city is measured against it. |
| **R²** | Share of the variation in revenue the model explains. 0 = nothing, 1 = everything. Model C: 0.903. |
| **RMSE** | Root mean squared error: the typical size of a prediction miss, in dollars. Model C test: $8.38. |
| **Train/test split** | Hide 20% of the data, learn from the other 80%, then score on the hidden part. It proves the model predicts and is not just memorizing. |
| **Standard error (SE)** | How much an estimate would wobble with slightly different data. Smaller means more precise. |
| **p-value** | If there were truly no effect, the chance of seeing a result at least this extreme. Below 0.05 means "unlikely to be chance." |
| **HC3 robust SE** | A safer standard error that allows big trips to have bigger errors than small trips. |
| **Interaction term** | A column made by multiplying two inputs (distance x surge). It lets the effect of one input depend on the other. |
| **Chi-square test** | Compares observed counts in a table to the counts expected if the two variables were unrelated: Σ(O - E)²/E. |
| **Expected count** | What a cell would hold if city made no difference: row total x column total / grand total. |
| **Degrees of freedom (df)** | How many numbers in a table can vary freely once the totals are fixed. For a 4 x 2 table, (4-1)(2-1) = 3. |
| **Cramér's V** | Strength of a chi-square relationship from 0 (none) to 1 (perfect). Ours are 0.011 and 0.019, which is negligible. |
| **Effect size** | *How big* a difference is (dollars, R², V), as opposed to *whether* it is statistically detectable (p-value). |
| **Population vs sample** | A sample is part of the data. The population is all of it. We have **every trip** in the database, so we report effect sizes first. p-values then describe chance variation in the process that generates trips. |
| **Leakage** | Using information in a model that would not be available at prediction time, often the answer in disguise. *Note:* the console summary also says "revenue leakage" to mean money lost to failed payments. That is a different idea. |
| **Midpoint decomposition** | Splitting revenue gaps into "trips" and "dollars per trip" parts using the average of the two cities as weights, so the parts add up exactly. |

---

## How to re-run

> [!TIP]
> **Three commands, run from the project folder.** The database is only ever opened read-only.
>
> ```bash
> # 1. install the libraries (numpy, matplotlib; scipy is for verify.py only)
> pip install -r requirements.txt
>
> # 2. run the full analysis: prints the report, writes data/ and data/charts/
> python -I analysis/analysis.py      # default DB: ./rideshare.db (or add --db path)
>
> # 3. independently verify the headline numbers: writes data/verification.md
> python -I analysis/verify.py
> ```
>
> - Run step 2 before step 3, because `verify.py` reads `data/results.json`.
> - `-I` runs Python in "isolated" mode, a safety habit that stops stray files in the folder from being loaded.
> - Add `--no-charts` to step 2 to skip drawing the charts.
> - Every SQL query can also be opened from `queries/` and run directly in DB Browser for SQLite.
