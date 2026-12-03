# Devil's Advocate Report: BUS 310 RideShare City Revenue Analysis

**Role:** independent outside check, done before seeing the main analysis.
**Data:** the course `rideshare.db` (now at the repo root; byte-identical to the copy reviewed), opened read-only (`file:...?mode=ro`).
**Code:** [`da_recompute.py`](da_recompute.py) (run with `python3 -I`). **Numbers:** [`da_numbers.json`](da_numbers.json).
**Tools:** numpy `lstsq` with hand-coded classical and HC3 standard errors (statsmodels is not installed here), coefficients cross-checked with scikit-learn, and `scipy.stats.chi2_contingency` cross-checked against a hand-computed chi-square.

---

## 0. Recomputed headline numbers (all preliminary claims CONFIRMED)

| City | Completed trips | Collected revenue | Per trip | Avg km | Fare/km | Min/km | Failed+refunded rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Houston | 4,432 | $183,343.31 | $41.37 | 22.25 | 1.907 | 1.56 | 2.50% |
| Los Angeles | 3,580 | $153,685.69 | $42.93 | 22.62 | 1.956 | 1.77 | 2.93% |
| New York | 4,836 | $136,999.77 | $28.33 | 13.85 | 2.115 | 1.94 | 2.79% |
| Chicago | 3,979 | $112,708.81 | $28.33 | 14.23 | 2.057 | 1.79 | 2.94% |

```sql
SELECT l.city, COUNT(*) AS trips,
       ROUND(SUM(CASE WHEN p.status='success' THEN p.amount ELSE 0 END),2) AS collected,
       ROUND(AVG(CASE WHEN p.status='success' THEN p.amount ELSE 0 END),4) AS per_trip
FROM trips t JOIN payments p ON p.trip_id=t.trip_id
JOIN locations l ON l.location_id=t.pickup_location_id
WHERE t.status='completed' GROUP BY l.city ORDER BY collected DESC;
```

**Gap decomposition (Houston vs each city, midpoint/Shapley split; the two parts sum exactly to the gap):**

| Houston vs | Gap | From volume | From $/trip |
|---|---:|---:|---:|
| Chicago | $70,634.50 | $15,785.69 (22%) | $54,848.81 (78%) |
| Los Angeles | $29,657.62 | $35,910.54 | -$6,252.92 (LA earns more per trip) |
| New York | $46,343.54 | -$14,078.84 (NY has MORE trips) | $60,422.38 |

**Model A (collected ~ city, Chicago baseline), n = 16,827:** R² = 0.0664, F = 399.1.
const 28.326 (SE 0.409); Houston +13.042 (SE 0.563, p ≈ 1e-116); LA +14.603 (SE 0.594, p ≈ 5e-131); **NY +0.003 (SE 0.552, p = 0.995)**.

**Model B (+ distance_km + surge_multiplier):** R² = 0.8106, RMSE $11.62.
const -30.276 (0.306); Houston -0.228 (0.263, p = 0.385); LA +0.626 (0.277, p = 0.024); NY +0.317 (0.249, p = 0.202); distance +1.6854/km (0.0085); surge +27.504 per 1.0x (0.169). VIFs are all below 1.7. The HC3 robust p-values are 0.365, 0.021 and 0.165 for the three city dummies.

**Chi-square #1, city × failed/refunded (completed):** χ² = 1.935, df = 3, p = 0.586, Cramér's V = 0.0107. Not significant.
**Chi-square #2, city × cancelled (completed + cancelled):** χ² = 7.036, df = 3, p = 0.0708, V = 0.0189. **Not significant at α = 0.05.** Rates: Houston 15.8%, LA 15.6%, NY 14.4%, Chicago 14.3%.

**Three hand checks (all agree):**
1. Houston per trip = 183,343.31 / 4,432 = **41.368**.
2. The Model A Houston coefficient equals the Houston mean minus the Chicago mean: 41.368 - 28.326 = **13.042**. The OLS result matches.
3. The chi-square computed by hand as Σ(O-E)²/E, with E = row×col/n, gives **1.9348** and **7.0362**, the same as scipy.

---

## 1. Ranked challenges

### #1 (MUST-ADDRESS, close to fatal for the "pricing" story): fares follow one deterministic formula that is identical in every city
**Claim under attack:** "Fare/km is higher in NY/Chicago", which implies that city pricing differs.
**Evidence:** Regressing `base_fare` on distance and duration fits exactly (max |residual| = $0.005), and the coefficients are the same in all four cities:
`base_fare = 2.50 + 1.10*distance_km + 0.20*duration_mins`, and `total_fare = round(base_fare * surge_multiplier, 2)` with 0 mismatches out of 20,000.
```python
X = np.c_[np.ones(n), df.distance_km, df.duration_mins]; np.linalg.lstsq(X, df.base_fare)
-> Chicago/Houston/LA/NY all [2.500, 1.100, 0.200]
```
The higher fare/km in NY and Chicago is therefore **mechanical**. The $2.50 flag fall is spread over shorter trips, and NY trips use more minutes per km (1.94 vs 1.56 in Houston), which adds $0.20/min. No city charges a different rate.
**Fix / Q&A answer:** Present the result as "same price list everywhere; the cities differ in trip length and trip count." Do not say NY or Chicago "price higher". This also explains Model B: once distance is controlled for, the city dummies fall to under $1 and are mostly not significant.

### #2 (MUST-ADDRESS): the per-trip gap is entirely trip length (a Simpson's-style confounder), not "the city"
**Evidence:** Within distance bins, average collected revenue per trip is nearly identical across cities. For example, at 10-15 km: Chicago $24.50, Houston $25.33, LA $25.44, NY $25.59. At 20-30 km: $45.91 / $46.36 / $46.51 / $46.24. The city coefficients fall from +13.04 and +14.60 (Model A) to -0.23 and +0.63 (Model B).
By pickup zone type, the ranking is mostly preserved. Houston leads in every zone type. LA airport ($46.75) is below Chicago airport ($48.32), and LA has the fewest airport pickups (349) but the longest commercial and residential trips (19.5 and 24.6 km). There is no full Simpson's reversal of the headline ranking, but the cause behind it is distance.
**Fix / Q&A answer:** "Houston and LA earn more per trip because their trips are about 60% longer (22 km vs 14 km). At equal distance and surge, a trip earns the same in every city." Treat this as a central finding, not a footnote.

### #3 (MUST-ADDRESS): the claim that distance is "known at request time" is weak in this database
**Evidence:**
- Distance on cancelled trips matches distance on completed trips (mean 17.99 vs 18.02 km, KS p = 0.60). However, cancelled trips **also** have `started_at` (100%) and `duration_mins` (100%), and the distance-duration correlation on cancelled trips (0.79) is the same as on completed trips (0.78). So "present on cancelled trips" would equally "prove" that duration is known before the trip, which it is not: on completed trips `duration_mins` equals `completed_at - started_at` exactly (100%). The data is synthetic, and the cancelled-trip argument proves nothing.
- `distance_km` correlates 0.94 with the straight-line distance between the pickup and dropoff zones (ratio median 1.20). That fits a route estimate. But it varies within a route pair (SD 2.6 km), and the billed fare uses it as the **metered** distance.
- The leakage check: adding duration (an after-the-trip value) gives R² = 1.0000 for gross fare. Model B avoids that, which is good.
**Fix / Q&A answer:** Rename Model B as an **explanatory / decomposition** model, or say "distance is a proxy for the upfront route estimate that apps quote at booking (pickup and dropoff are known at request; distance tracks the zone-to-zone straight-line distance with r = 0.94)." Do not lean on the cancelled-trip argument. Surge is defensible as known at request: its rate is the same for cancelled and completed trips (25% vs 24% with surge above 1), and it is clearly set by time of day (about 73% of trips at 7-8am and 5-7pm vs about 5% midday).

### #4 (MUST-ADDRESS): the linear specification is wrong in form, because the true fare is multiplicative
**Evidence:** Fare = (2.5 + 1.1·km + 0.2·min) × surge. Model B's residuals curve with distance: the mean residual is -1.03 at 0-5 km, +1.04 at 10-20 km and **-7.81 at 50+ km**. Adding `distance × surge` raises R² from 0.811 to **0.903** (RMSE from 11.62 to 8.34), and the main distance effect becomes insignificant (0.017, p = 0.25) while the interaction is 1.32. Breusch-Pagan LM = 2,583 (p ≈ 0), so the errors are strongly heteroskedastic. Residual skew is -1.60 and excess kurtosis 15.1, driven by the $0 rows.
**Fix / Q&A answer:** Either add `distance_km*surge_multiplier`, or report HC3 robust SEs. The HC3 SEs change no conclusion: the city p-values are 0.365 / 0.021 / 0.165. Say in one line: "the residual plot shows curvature because surge multiplies the whole fare; an interaction term fixes most of it."

### #5 (MUST-ADDRESS, wording): "revenue" is gross collected fares, not company revenue or profit
**Evidence:** The database has no driver-payout, commission or cost table (tables: locations, trips, payments, reviews, cancellations, drivers, riders, users). `payments.amount` is the full fare the rider paid.
**Fix:** Call it "collected gross fares (gross bookings)". Say that platform take-rate and driver pay are unknown, so no profit or margin claim can be made.

### #6 (MUST-ADDRESS): the cancellation chi-square is NOT significant
p = 0.0708 (V = 0.019). If the presentation says "Houston/LA cancel more", that is not supported at α = 0.05. Including in_progress trips as non-cancelled gives p = 0.084. The payment-failure test (p = 0.586, V = 0.011) is clearly null, and so is the 3-way test of success/failed/refunded (p = 0.153).
**Q&A answer:** "City does not meaningfully predict cancellations or payment failures. Collection risk is the same everywhere, so it cannot explain the revenue gap." That is a useful negative result.

### #7 (MUST-ADDRESS, framing): volume gaps follow driver supply
**Evidence:** Every driver works only in their home city (driver `users.city` = pickup city for 100% of trips). Driver counts: Houston 110, NY 109, Chicago 91, LA 90. These closely track completed-trip counts (4,432 / 4,836 / 3,979 / 3,580), about 40-44 completed trips per driver in each city.
**Q&A answer:** "The volume part of the gap tracks how many drivers each city has; it is not a demand finding." Present the volume effect as association, not cause.

### #8 (MINOR): treating failed/refunded as $0 adds zeros but does not change conclusions
**Evidence:** 468 completed trips (2.78%) collected $0. Their `payments.amount` always equals `total_fare` (0 mismatches), so a "refund" refunds the full listed amount, and the assumption is consistent with the data (partial refunds cannot be seen). Dropping the 468 rows: R² rises to 0.882, the distance and surge coefficients barely move (1.75 and 28.3), and the Houston dummy becomes -0.52 (p = 0.012). The headline ranking is the same under gross fares and collected revenue: Houston > LA > NY > Chicago. Lost revenue: Chicago $3,809; Houston $4,676; LA $4,728; NY $4,639.
**Fix:** Mention it as a robustness check. Note that the city dummies in Model B are economically trivial (under $1) whichever version is used.

### #9 (MINOR): 207 "in_progress" trips that are years old
87 of them were requested in 2022. These are stale records, not live rides, with $7,375 of listed fares (Houston $2,672). Excluding them is correct, but say so. The ranking cannot change.

### #10 (MINOR): sample vs population, and whether p-values mean anything
The 16,827 completed trips are every trip in the database, not a random sample. **Defensible answer:** treat the 30 months as one realisation of an ongoing process (a superpopulation view), with p-values answering "could a gap this size come from random trip-to-trip variation?" With n ≈ 17k, everything large is significant, so lead with **effect sizes** (dollars, R², Cramér's V) rather than p-values.

### #11 (MINOR, warning): do not use the rider's city
A rider's `users.city` matches the pickup city only about 25% of the time (it is random), so it is useless for geography. Pickup city is right: **0 of 20,000 trips have a pickup city different from the dropoff city**, and the driver's city matches 100%.

### Non-issues (checked and clean)
| Check | Result |
|---|---|
| payments.amount = trips.total_fare | 0 mismatches / 16,827 |
| trips.payment_method vs payments.method | 0 mismatches |
| One payment per completed trip; none on cancelled or in_progress trips | max 1; 0 |
| Zero/negative distance, fare, duration | 0 rows (min distance 0.5 km, min fare $3.65) |
| Surge outside 1.0-3.0 | 0 rows |
| Different date ranges by city | All four cover 2022-01-01 to 2024-06-29, 30 months each. 2024 is a half year for every city, so it is fair, but don't compare yearly totals with 2024 |
| Multicollinearity city × distance | VIF ≤ 1.67 |
| Cancelled trips carry `total_fare` | They do. Never `SUM(total_fare)` without `status='completed'` |

---

## 2. Suggested reframing for the central answer
> Houston collects the most ($183.3k), then LA ($153.7k), NY ($137.0k) and Chicago ($112.7k). Every city uses the same fare formula ($2.50 + $1.10/km + $0.20/min, times surge), so the gaps come from **how long trips are** and **how many there are**, not from price. Against Chicago, about 78% of Houston's lead comes from longer trips and 22% from more trips. NY beats Chicago purely on volume (same $28.33 per trip). LA has the fewest trips but the longest. Payment-failure and cancellation rates do not differ meaningfully by city (Cramér's V < 0.02).
