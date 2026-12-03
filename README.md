# Which City Drives RideShare Revenue, and Why?

**BUS 310 Business Intelligence & Statistics: Final Project** · Connor Hairgrove
*Splitting a four-city revenue gap into "more trips" and "more revenue per trip", using SQL and statistics written by hand in Python.*

![Python](https://img.shields.io/badge/Python-3.13%20tested-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-read--only-003B57?logo=sqlite&logoColor=white)
![Stats](https://img.shields.io/badge/stats-hand--coded-6f42c1)
![Verification](https://img.shields.io/badge/verification-52%2F52%20pass-2ea44f)
![Baseline](https://img.shields.io/badge/baseline-25%2F25%20match-2ea44f)
![AI](https://img.shields.io/badge/AI-disclosed-orange)

---

## The answer in one paragraph

**Houston generates the most collected revenue: $183,343.31, or 31.2% of the $586,737.58 that all four cities collected from completed trips.** The other three cities trail Houston by a combined **$146,636**. Of that gap, **74% ($109,018) comes from lower revenue per trip** and only **26% ($37,617) from fewer trips**. Revenue per trip is lower because trips are shorter, not because prices differ. Houston and Los Angeles trips average **about 22 km**, while New York and Chicago trips average **about 14 km**. All four cities use **one fare formula**, with **0 mismatches across 20,000 trips**. In the regression, the Houston and LA premiums of **$13–15 per trip** in Model A (city only) shrink to **under $1** once distance and surge are controlled. R² rises from **0.066 → 0.811 → 0.903**, and the final model scores **test R² = 0.906** on trips it never saw. Payment failure and cancellation **do not differ in any meaningful way by city** (χ² p = 0.586 and p = 0.071, Cramér's V ≤ 0.019).

<p align="center">
  <img src="output/charts/01_revenue_by_city.png" width="88%" alt="Total collected revenue by city">
  <br><em>Houston leads total collected revenue, and Los Angeles is second despite having the fewest completed trips.</em>
</p>

---

## Presentation

- **Slide deck (12 slides, speaker notes included):** [Which City Drives RideShare Revenue, and Why?](https://claude.ai/artifact/8bHxQ72D7DkSDFHVjSGWUL)
- **Speaker script, run of show and Q&A prep:** [`docs/presentation_talking_points.md`](docs/presentation_talking_points.md)
- To present from this repo instead, follow the README top to bottom: the answer, then the charts, the pipeline, the results and the rubric map.

---

## Contents

1. [Central question](#central-question)
2. [Pipeline (the GitHub equivalent of a KNIME workflow)](#pipeline-the-github-equivalent-of-a-knime-workflow)
3. [Results](#results)
4. [Recommendation](#recommendation)
5. [Limitations](#limitations)
6. [Stewardship & worldview](#stewardship--worldview)
7. [How we know the numbers are right](#how-we-know-the-numbers-are-right)
8. [Rubric map](#rubric-map)
9. [AI disclosure](#ai-disclosure)
10. [Reproduce it](#reproduce-it)
11. [Repository structure](#repository-structure)

---

## Central question

> **Which of the four cities generates the most collected revenue from completed trips, and how much of the gap between cities comes from completed-trip volume versus average collected revenue per trip?**

| | |
|---|---|
| **Metric** | Collected revenue per completed trip. A trip's revenue is `payments.amount` when the payment status is `success`. Failed and refunded payments count as $0. |
| **Comparison** | The four cities (Chicago, Houston, Los Angeles, New York), grouped by **pickup** city |
| **Decision** | Should each city grow through **more trips** (driver supply, demand) or through **more revenue per trip** (trip mix)? |
| **Population** | All **16,827 completed trips**, January 2022 to June 2024. Excluded: 2,966 cancelled and 207 in-progress trips. |
| **Unit of analysis** | One completed trip (one row per trip; every completed trip has exactly one payment) |

**Why this split matters:** revenue = trips × revenue per trip. A gap caused by volume calls for more drivers. A gap caused by revenue per trip calls for a different trip mix. The two causes lead to different decisions.

---

## Pipeline (the GitHub equivalent of a KNIME workflow)

The course uses KNIME workflows; the instructor approved GitHub + Python as the substitute for this project. This project builds the same node-by-node workflow as numbered SQL files and Python steps, so every step can be read, re-run and checked on GitHub.

```mermaid
flowchart LR
    DB[("RideShare.db (read-only)")]
    S0["00 baseline queries"]
    S1["01 population checks"]
    S2["02 city revenue"]
    S3["03 regression dataset"]
    S45["04-05 chi-square tables"]
    S68["06-08 fare, driver and route checks"]
    AN["analysis.py + stats_by_hand.py"]
    CH["charts.py: 8 charts"]
    OUT[("output/ results.json, CSVs")]
    VER["verify.py: 52 checks"]
    REC["reconcile_baseline.py: 25 + 3 checks"]

    DB --> S1 & S2 & S3 & S45 & S68
    S1 & S2 & S3 & S45 & S68 --> AN
    AN --> CH --> OUT
    AN --> OUT
    OUT --> VER
    DB -. "queried a second way" .-> VER
    DB --> S0 --> REC
    OUT --> REC
```

| Step | File | What it does (KNIME node it replaces) | Output |
|:-:|---|---|---|
| 0 | [`sql/00_baseline_queries.sql`](sql/00_baseline_queries.sql) | Every query from the planning sessions, saved word for word | Planning numbers |
| 1 | [`sql/01_population_checks.sql`](sql/01_population_checks.sql) | Confirms trip statuses, one payment per trip, no missing values (*DB Query Reader*) | `population_checks` in results.json |
| 2 | [`sql/02_city_revenue.sql`](sql/02_city_revenue.sql) | Trips and collected revenue per city (*GroupBy*) | `city_summary.csv` |
| 3 | [`sql/03_regression_dataset.sql`](sql/03_regression_dataset.sql) | One row per trip; leaves out columns recorded after the trip, which would leak the answer (*Column Filter*) | Regression input |
| 4 | [`sql/04_payment_failure_by_city.sql`](sql/04_payment_failure_by_city.sql) | City × payment failure counts (*Crosstab*) | `chi2_payment_table.csv` |
| 5 | [`sql/05_cancellation_by_city.sql`](sql/05_cancellation_by_city.sql) | City × cancellation counts (*Crosstab*) | `chi2_cancel_table.csv` |
| 6 | [`sql/06_fare_formula_check.sql`](sql/06_fare_formula_check.sql) | Tests whether every city prices trips with the same formula | `fare_formula_check.csv` |
| 7 | [`sql/07_drivers_by_city.sql`](sql/07_drivers_by_city.sql) | Active drivers vs. trips per city (the volume side) | `drivers_by_city.csv` |
| 8 | [`sql/08_route_distance_check.sql`](sql/08_route_distance_check.sql) | Compares `distance_km` with the straight-line pickup-to-dropoff distance | `route_distance_r` |
| 9 | [`analysis/stats_by_hand.py`](analysis/stats_by_hand.py) | OLS, standard errors, HC3, t / F / χ² p-values, Cramér's V, Wilson intervals, all hand-coded (*Linear Regression Learner, Chi-Square*) | Used by step 10 |
| 10 | [`analysis/analysis.py`](analysis/analysis.py) | Runs steps 1–8, gap decomposition, Models A/B/C, 80/20 split, both chi-square tests | [`output/results.json`](output/results.json), CSVs, [`console_report.txt`](output/console_report.txt) |
| 11 | [`analysis/charts.py`](analysis/charts.py) | Eight presentation charts (*Image Writer*) | [`output/charts/`](output/charts) |
| 12 | [`analysis/verify.py`](analysis/verify.py) | Recomputes 52 numbers a different way (separate SQL, SVD, scipy) | [`output/verification.md`](output/verification.md) |
| 13 | [`analysis/reconcile_baseline.py`](analysis/reconcile_baseline.py) | Re-runs step 0 and matches every planning number to the final analysis | [`output/baseline_reconciliation.md`](output/baseline_reconciliation.md) |

There is a plain-English, step-by-step explanation of every file in [`docs/code_walkthrough.md`](docs/code_walkthrough.md).

---

## Results

### 1. Revenue by city

| City | Completed trips | Collected revenue | Share | $ per trip | Avg distance | Avg surge |
|---|---:|---:|---:|---:|---:|---:|
| **Houston** | 4,432 | **$183,343.31** | **31.2%** | $41.37 | 22.3 km | 1.25 |
| Los Angeles | 3,580 | $153,685.69 | 26.2% | $42.93 | 22.6 km | 1.25 |
| New York | 4,836 | $136,999.77 | 23.3% | $28.33 | 13.8 km | 1.27 |
| Chicago | 3,979 | $112,708.81 | 19.2% | $28.33 | 14.2 km | 1.26 |
| **Total** | **16,827** | **$586,737.58** | 100% | $34.87 | | |

New York completes the **most** trips but finishes third, because its trips are short.

### 2. Gap decomposition: volume vs. revenue per trip (vs. Houston)

The midpoint decomposition splits each gap into two parts that add up **exactly** to the gap. The leftover for every city is $0.00.

| City | Gap to Houston | From fewer trips (volume) | From revenue per trip |
|---|---:|---:|---:|
| Los Angeles | −$29,657.62 | −$35,910.54 | +$6,252.92 |
| New York | −$46,343.54 | +$14,078.84 | −$60,422.38 |
| Chicago | −$70,634.50 | −$15,785.69 | −$54,848.81 |
| **Combined** | **−$146,635.66** | **−$37,617.39 (26%)** | **−$109,018.27 (74%)** |

<p align="center">
  <img src="output/charts/02_gap_decomposition.png" width="88%" alt="Gap decomposition vs Houston">
  <br><em>LA trails Houston only on volume. New York and Chicago trail Houston on revenue per trip.</em>
</p>

### 3. Why revenue per trip differs: trip length, not price

* **One fare formula everywhere:** `base_fare = 2.50 + 1.10 × km + 0.20 × min`, then multiplied by surge. It matches **all 20,000 trips with 0 mismatches** ([`sql/06`](sql/06_fare_formula_check.sql)).
* `distance_km` tracks the straight-line pickup-to-dropoff distance at **r = 0.94**, so it works as a stand-in for the route estimate quoted at booking ([`sql/08`](sql/08_route_distance_check.sql)).

<p align="center">
  <img src="output/charts/08_revenue_by_distance_band.png" width="88%" alt="Revenue per trip by distance band">
  <br><em>A trip of the same length earns about the same in every city. The four lines overlap, so the cities differ in trip-length mix, not in price.</em>
</p>

### 4. Regression: does city still matter once trip length is known?

Linear regression (OLS), fitted by the normal equations in [`stats_by_hand.py`](analysis/stats_by_hand.py). Target: collected revenue per trip. Chicago is the baseline city. Training and test sets come from an 80/20 split (seed 42): 13,462 trips to fit, 3,365 to test.

| Model | Predictors | R² | Adj. R² | RMSE | Test R² | Test RMSE |
|---|---|---:|---:|---:|---:|---:|
| A | city only | 0.066 | 0.066 | $25.80 | 0.066 | $26.43 |
| B | city + distance + surge | 0.811 | 0.811 | $11.62 | 0.814 | $11.81 |
| **C** | B + distance × surge | **0.903** | **0.903** | **$8.33** | **0.906** | **$8.38** |

For comparison, simply predicting the average for every trip gives a test RMSE of $27.36. Nested F-tests: A → B, F = 33,056; B → C, F = 15,865 (both p < 0.001).

| City premium vs. Chicago ($/trip) | Model A | Model B | Model C |
|---|---:|---:|---:|
| Houston | **+13.04** | −0.23 | −0.17 |
| Los Angeles | **+14.60** | +0.63 | +0.77 |
| New York | +0.00 | +0.32 | +0.49 |

<p align="center">
  <img src="output/charts/04_city_coefficients_by_model.png" width="88%" alt="City coefficients across models">
  <br><em>Once distance and surge are controlled, the $13–15 city premiums shrink to under $1.</em>
</p>

Model C adds the distance × surge term because surge multiplies the *whole* fare. That term removes the curved residual pattern in Model B ([chart 07](output/charts/07_residuals_model_b_vs_c.png)).

### 5. Chi-square tests: is the problem failed payments or cancellations?

| Test | Population | χ² | df | p | Cramér's V | Min expected | Verdict (α = 0.05) |
|---|---|---:|:-:|---:|---:|---:|---|
| City × payment failed/refunded | 16,827 completed trips | 1.935 | 3 | 0.586 | 0.011 | 99.6 | Not significant |
| City × cancelled | 19,793 completed + cancelled | 7.036 | 3 | 0.071 | 0.019 | 635.4 | Not significant |

| City | Payment failed/refunded | Cancelled |
|---|---:|---:|
| Chicago | 2.94% | 14.30% |
| Houston | 2.50% | 15.77% |
| Los Angeles | 2.93% | 15.57% |
| New York | 2.79% | 14.38% |

Every city loses about the same share of revenue to failed payments and to cancellations, so neither one explains the gap.

**More charts:** [03 distance vs. revenue per trip](output/charts/03_distance_vs_revenue_per_trip.png) · [05 predicted vs. actual (test set)](output/charts/05_predicted_vs_actual_test.png) · [06 failure and cancellation rates](output/charts/06_failure_and_cancellation_rates.png) · [07 residuals, Model B vs. C](output/charts/07_residuals_model_b_vs_c.png)

---

## Recommendation

1. **New York and Chicago: change the trip mix, not the price.** Their trips average **14 km against 22 km** in Houston and LA. Go after longer trips, such as airport and cross-town runs, and keep growing volume through driver supply.
2. **Houston and Los Angeles: protect volume.** Completed trips track active drivers almost one-for-one (**r = 0.97**, about 46–49 trips per active driver in every city). Losing drivers means losing trips.
3. **Test any pricing change before rolling it out.** The data shows one formula everywhere, not a city pricing advantage, so a price change is a new experiment.
4. **Don't spend on city-specific payment or cancellation fixes.** Rates are statistically the same across cities, so any fix should be company-wide.

---

## Limitations

* **Revenue is not profit.** The data has gross fares only, with no driver pay, commissions or costs.
* **Distance is a proxy for the upfront route estimate.** It tracks straight-line distance at r = 0.94, but it is recorded with the trip. Model C explains revenue; it is not a booking-time pricing tool.
* **30-month window** (January 2022 to June 2024). The volume-to-driver link is an association, not proof that adding drivers causes more trips.
* **Refunds are assumed to be full** ($0 collected). The data has no partial-refund amounts.
* **This is the full population, not a sample**, so almost any difference is "significant". The analysis leads with effect sizes (dollars, R², Cramér's V), not p-values.
* **The course reference sheet differs from the database** on riders and reviews. The analysis uses the database, and neither table affects the central question ([details](output/baseline_reconciliation.md)).

---

## Stewardship & worldview

The **Parable of the Talents (Matthew 25:14–30)** is about putting resources where they bear fruit. This analysis shows where the next dollar of effort will actually pay off: trip mix in New York and Chicago, driver supply in Houston and LA.

**Proverbs 11:1** says *"A false balance is an abomination to the Lord, but a just weight is his delight."* The data shows **one transparent fare formula, with zero mismatches in 20,000 trips**, so riders in every city pay by the same rule. Any future pricing should keep that standard.

Behind every trip is a **driver earning a living**. Growth should come from more good trips for drivers, not from squeezing them.

---

## How we know the numbers are right

| Check | What it proves | Result |
|---|---|:-:|
| [`output/verification.md`](output/verification.md) | Every headline number recomputed a **different way**: separate SQL, `np.linalg.lstsq` (SVD), and `scipy` (used for verification only) | **52 / 52 PASS** |
| [`output/baseline_reconciliation.md`](output/baseline_reconciliation.md) | Every planning query re-run and matched to the final analysis, plus 3 numbers recomputed with plain Python loops | **25 / 25 match + 3 / 3** |
| [`docs/three_number_check.md`](docs/three_number_check.md) | Three numbers checked by hand and with a second tool, with the working shown | Confirmed |
| [`docs/devils_advocate/`](docs/devils_advocate/devils_advocate_report.md) | An independent agent recomputed everything **without seeing the main analysis**, then challenged the logic | Corrected the story (see below) |

**What the Devil's Advocate changed:** the first draft said New York and Chicago "charge more per kilometer". The review found a single fare formula, so the story became *trip length, not price*. It also found the curve in Model B's residuals, which led to Model C.

---

## Rubric map

| # | Rubric criterion | Where it is satisfied |
|:-:|---|---|
| 1 | **Produce analysis workflows** (KNIME → GitHub/Python) | [Pipeline](#pipeline-the-github-equivalent-of-a-knime-workflow): mermaid workflow and step table; [`sql/`](sql), [`analysis/`](analysis); KNIME node mapping in [`code_walkthrough.md`](docs/code_walkthrough.md) |
| 2 | **Derive insights for decision-making** | [The answer](#the-answer-in-one-paragraph), [Recommendation](#recommendation), [gap decomposition](#2-gap-decomposition-volume-vs-revenue-per-trip-vs-houston) |
| 3 | **Critically evaluate statistical arguments** | [Devil's Advocate report](docs/devils_advocate/devils_advocate_report.md), [Limitations](#limitations), leakage guard in [`sql/03`](sql/03_regression_dataset.sql), effect sizes over p-values, HC3 robust SEs |
| 4 | **Communicate findings** | Eight titled charts in [`output/charts/`](output/charts), [`presentation_talking_points.md`](docs/presentation_talking_points.md) |
| 5 | **Professional communication** | This README, [`code_walkthrough.md`](docs/code_walkthrough.md), [`checkpoint1_revised.md`](docs/checkpoint1_revised.md) with change log |
| 6 | **Analyze business data with statistics & BI tools** | SQL on SQLite; hand-coded OLS (Models A/B/C), F-tests, two chi-square tests, Wilson CIs in [`stats_by_hand.py`](analysis/stats_by_hand.py); [`results.json`](output/results.json) |
| 7 | **Leadership and production** | Led a **5-agent AI team** with set roles, a run order and quality checks: Python → Devil's Advocate (working blind) → Explainer → Talking Points → GitHub, gated by 52/52 verification and 25/25 reconciliation ([`agent_prompts.md`](docs/agent_prompts.md)) |
| 8 | **Business strategy synthesis with a biblical worldview** | [Stewardship & worldview](#stewardship--worldview): Matthew 25:14–30, Proverbs 11:1, fair treatment of drivers |

---

## AI disclosure

**Tool:** Claude (Anthropic), used as directed throughout, as the course allows. Every prompt Connor gave is logged in [`docs/AI_Disclosure_Prompt_Log.md`](docs/AI_Disclosure_Prompt_Log.md). Every prompt given to an AI agent is saved word for word in [`docs/agent_prompts.md`](docs/agent_prompts.md).

| # | Agent | Role | Ran after |
|:-:|---|---|---|
| 1 | Python Agent | Built the SQL and the hand-coded statistical analysis, charts and verification | Start |
| 2 | Devil's Advocate | Recomputed everything independently, **without seeing agent 1's work**, and challenged the logic | Start (working separately) |
| 3 | Explainer | Wrote the plain-English code walkthrough for teaching | 1 |
| 4 | Talking Points | Wrote the timed presentation script and Q&A | 2 |
| 5 | GitHub | Assembled, checked and published this repository | All |

* **All statistics were written by hand in code** ([`stats_by_hand.py`](analysis/stats_by_hand.py)). No library function ran the t-tests, chi-square tests or regressions. numpy is used for matrix algebra only, and `scipy` appears only in `verify.py` to cross-check the results.
* **The database was opened read-only** (`sqlite3 'file:...?mode=ro'`). Nothing was ever written to it.
* All SQL is saved and can be re-run. No number in this README comes from a query that isn't in [`sql/`](sql).

---

## Reproduce it

```bash
pip install -r requirements.txt

# run from the repository root; point --db at your copy of RideShare.db
python3 -I analysis/analysis.py           --db /path/to/RideShare.db   # analysis, outputs, charts
python3 -I analysis/verify.py             --db /path/to/RideShare.db   # 52 independent checks
python3 -I analysis/reconcile_baseline.py --db /path/to/RideShare.db   # planning numbers vs. final
```

All three scripts exit with code 0 and regenerate the files in `output/`.

> **The database is not in this repository.** `RideShare.db` contains personal data (names, emails and phone numbers in the `users` table), so `.gitignore` blocks `*.db` and `*.sqlite`. No personal data appears in any output.

---

## Repository structure

```text
bus310-rideshare-city-revenue/
├── README.md                          ← you are here
├── requirements.txt                   numpy, matplotlib (+ scipy for verification only)
├── sql/                               re-runnable, read-only SQL (the workflow "nodes")
│   ├── 00_baseline_queries.sql        planning-session queries, word for word
│   ├── 01_population_checks.sql
│   ├── 02_city_revenue.sql
│   ├── 03_regression_dataset.sql
│   ├── 04_payment_failure_by_city.sql
│   ├── 05_cancellation_by_city.sql
│   ├── 06_fare_formula_check.sql
│   ├── 07_drivers_by_city.sql
│   └── 08_route_distance_check.sql
├── analysis/
│   ├── stats_by_hand.py               OLS, SEs, HC3, p-values, chi-square, Cramér's V
│   ├── analysis.py                    main pipeline → output/
│   ├── charts.py                      8 presentation charts
│   ├── verify.py                      52 independent checks → verification.md
│   └── reconcile_baseline.py          planning vs. final → baseline_reconciliation.md
├── output/
│   ├── results.json                   every number, machine-readable
│   ├── console_report.txt             full printed run
│   ├── verification.md                52 / 52 PASS
│   ├── baseline_reconciliation.md     25 / 25 match + 3 checked a second way
│   ├── *.csv                          city summary, decompositions, regression, chi-square tables
│   └── charts/                        01–08 PNG charts
└── docs/
    ├── AI_Disclosure_Prompt_Log.md    every prompt + what the AI did
    ├── agent_prompts.md               the 5 agent prompts, word for word
    ├── checkpoint1_revised.md         Checkpoint 1 with change log
    ├── code_walkthrough.md            plain-English, teachable walkthrough
    ├── three_number_check.md          three numbers confirmed by hand / second tool
    ├── presentation_talking_points.md timed script + Q&A
    └── devils_advocate/               independent review (report, code, numbers)
```

---

<sub>BUS 310 · Business Intelligence & Statistics · Final Project · Data: RideShare.db (course-provided, not redistributed)</sub>
