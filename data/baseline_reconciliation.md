# Baseline Reconciliation

**Result: ALL BASELINE NUMBERS MATCH ✅**

This report re-runs every query from the planning sessions (`queries/00_baseline_queries.sql`) and checks each result against the number stated during planning and the final analysis (`data/results.json`). Read-only throughout.

## 0. Instructor baseline (AGENTS.md)

Raw `total_fare` values of every completed trip (`queries/00_baseline_queries.sql`, block `B00_instructor_baseline`) were counted, averaged and turned into a sample SD in plain Python loops, then compared with the AGENTS.md targets and with `data/results.json`.

| Number | AGENTS.md target | Python loop | Final analysis | Match |
|---|---:|---:|---:|:-:|
| Completed trips | 16827 | 16827 | 16827 | ✅ |
| Mean fare ($) | 35.93 | 35.93 | 35.93 | ✅ |
| SD of fare, sample ($) | 26.44 | 26.44 | 26.44 | ✅ |
| Billed - failed - refunded = collected ($) | 586737.58 | 586737.58 | 586737.58 | ✅ |

Bridge: billed $604,589.92 − failed $12,314.85 − refunded $5,537.49 = collected $586,737.58, i.e. $35.93 billed vs. $34.87 collected per completed trip.

## 1. Planning numbers vs. re-run vs. final analysis

| Number | Stated in | Planning | Re-run today | Final analysis | Match |
|---|---|---:|---:|---:|:-:|
| completed trips | Prompt 2 | 16827 | 16827 | 16827 | ✅ |
| cancelled trips | Prompt 2 | 2966 | 2966 | 2966 | ✅ |
| in-progress trips | Prompt 2 | 207 | 207 | 207 | ✅ |
| failed payments | Prompt 2 | 325 | 325 | 325 | ✅ |
| refunded payments | Prompt 2 | 143 | 143 | 143 | ✅ |
| completed trips missing a payment | Prompt 2 | 0 | 0 | — | ✅ |
| trips with duplicate payments | Prompt 2 | 0 | 0 | — | ✅ |
| Houston revenue ($, rounded) | Prompt 2 | 183343 | 183343 | 183343 | ✅ |
| Los Angeles revenue ($, rounded) | Prompt 2 | 153686 | 153686 | 153686 | ✅ |
| New York revenue ($, rounded) | Prompt 2 | 137000 | 137000 | 137000 | ✅ |
| Chicago revenue ($, rounded) | Prompt 2 | 112709 | 112709 | 112709 | ✅ |
| Houston $/trip | Prompt 2 | 41.37 | 41.37 | 41.37 | ✅ |
| Los Angeles $/trip | Prompt 2 | 42.93 | 42.93 | 42.93 | ✅ |
| New York $/trip | Prompt 2 | 28.33 | 28.33 | 28.33 | ✅ |
| Chicago $/trip | Prompt 2 | 28.33 | 28.33 | 28.33 | ✅ |
| Houston avg km | Prompt 6 | 22.25 | 22.25 | 22.25 | ✅ |
| New York avg km | Prompt 6 | 13.85 | 13.85 | 13.85 | ✅ |
| Chicago payment fail % | Prompt 7 | 2.94 | 2.94 | 2.94 | ✅ |
| Houston payment fail % | Prompt 7 | 2.5 | 2.5 | 2.5 | ✅ |
| Los Angeles payment fail % | Prompt 7 | 2.93 | 2.93 | 2.93 | ✅ |
| New York payment fail % | Prompt 7 | 2.79 | 2.79 | 2.79 | ✅ |
| Chicago cancel % | Prompt 8 | 14.3 | 14.3 | 14.3 | ✅ |
| Houston cancel % | Prompt 8 | 15.77 | 15.77 | 15.77 | ✅ |
| Los Angeles cancel % | Prompt 8 | 15.57 | 15.57 | 15.57 | ✅ |
| New York cancel % | Prompt 8 | 14.38 | 14.38 | 14.38 | ✅ |

## 2. Three numbers checked a second way

Method: raw rows were pulled with a plain SELECT (no SUM, AVG or GROUP BY in SQL) and every total was added up in a Python loop. This is a separate route from the SQL aggregation and from the matrix math in `stats_by_hand.py`.

| Number | SQL / hand-coded stats | Python loop (second way) | Final analysis | Match |
|---|---:|---:|---:|:-:|
| Houston collected revenue | 183343.31 | 183343.31 | 183343.31 | ✅ |
| Model A Houston coefficient ($) | 13.0422 | 13.0422 | 13.0422 | ✅ |
| Chi-square: payment failure × city | 1.9348 | 1.9348 | 1.9348 | ✅ |

Why check 2 works: a regression with only city dummies gives coefficients equal to the difference in city averages, so basic arithmetic must reproduce the matrix result.

## 3. Course reference sheet vs. the actual database

| Table | Reference sheet | Database | Status |
|---|---:|---:|---|
| users | 2,000 | 2,000 | ✅ matches |
| drivers | 400 | 400 | ✅ matches |
| riders | 1,700 | 1,600 | ⚠️ differs: use the database |
| locations | 40 | 40 | ✅ matches |
| trips | 20,000 | 20,000 | ✅ matches |
| payments | ~17,000 | 16,827 | ✅ matches |
| reviews | ~12,000 | 15,136 | ⚠️ differs: use the database |
| cancellations | ~3,000 | 2,966 | ✅ matches |

| Built-in pattern | Reference sheet | Database |
|---|---|---|
| Trips cancelled | ~15% | 14.83% |
| Cancellations by riders | 70% | 69.76% |
| Completed trips reviewed | ~60% | 72.03% |
| Payments failed or refunded | 2–3% | 2.78% |
| Surge range | 1.5–3.0× (when on) | 1.0–3.0× |

**Where the sheet and the database differ, the analysis uses the database.** The sheet's 'riders 1,700' and 'reviews ~12,000' do not match the file provided (1,600 and 15,136). This does not affect the central question, which uses trips, payments and locations; all three match the sheet.
