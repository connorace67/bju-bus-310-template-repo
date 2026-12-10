# Presentation Notes Template (filled in)
Prep Guide page 7 · Board: *Which City Drives RideShare Revenue?* · Members: Connor Hairgrove (individual)

1. **Headline:** Houston wins on longer trips, not higher prices.
2. **Business question, decision-maker, decision:** Which city brings in the most collected revenue, and is the gap trip count or dollars per trip? RideShare leadership needs the answer to decide where to put driver incentives, marketing and pricing.
3. **Data:**
   - **Source:** RideShare.db, Jan 2022–Jun 2024, opened read-only.
   - **One row:** one completed trip.
   - **Rows:** 20,000 requests → 16,827 completed. Dropped 2,966 cancelled and 207 in progress.
   - **Joins:** payments and pickup city, 0 rows lost.
   - **Revenue:** successful payments only. Failed or refunded payments count as $0.
   - **Baseline:** the instructor's baseline was reproduced first: 16,827 trips, $35.93 mean fare, $26.44 SD.
4. **Method and why it fits:**
   - **Split:** collected revenue = trips × $ per trip, so each city's gap splits exactly into a trip-count part and a per-trip part.
   - **Regression:** a linear regression predicts a trip's revenue from city, trip length and surge, because the outcome is a dollar amount.
   - **Chi-square:** two tests check whether payment failures or cancellations happen more in some cities, because those outcomes are yes/no categories.
5. **Key output:**
   - **The split:** 74% of the $146,636 gap is lower $ per trip.
   - **The model:** it explains 90% of revenue per trip and misses by about $8 on new trips.
   - **Per km:** each extra km adds +$1.69 per trip (95% CI $1.67 to $1.70).
   - **City effect:** Houston vs Chicago for the same trip is −$0.17 (95% CI −$0.54 to +$0.20).
6. **Assumptions → how checked → result:**
   - **Clean data:** checked for duplicates and impossible values; none found.
   - **Linearity:** the residuals curved, so we added length × surge.
   - **Even spread:** the errors fan out, so we used HC3 robust errors and got the same answer.
   - **Collinearity:** VIF below 1.7.
   - **Chi-square:** smallest expected count is about 100.
   - **Normality:** there's a $0 spike from failed payments, but the ranking holds without them.
7. **Interpretation:**
   - **Price:** every city charges the same: 0 fare mismatches in 20,000 trips.
   - **Trip length:** Houston and LA trips are longer, 22–23 km vs 14 km.
   - **What drives revenue:** trip length and surge explain 90% of revenue per trip, and city adds almost nothing.
   - **Payments and cancellations:** these don't differ by city (Cramér's V < 0.02). Statistically significant or not, the effects are tiny.
8. **Insight and recommendation:**
   - **So what:** New York gives up about $60K through lower revenue per trip despite running more trips.
   - **Pilot 1:** marketing and partner ops run airport and cross-town promotions in New York and Chicago zones for 60 days, measuring $ per trip against control zones.
   - **Pilot 2:** driver operations runs a retention offer in Houston and LA.
   - **Evidence:** slides 5–7.
9. **Limits, confounder, next steps:**
   - **Limits:** this is revenue, not profit, and shows a relationship, not cause.
   - **Confounder:** airport share, time of day or trip minutes. Houston still leads within every zone type.
   - **Next:** add cost data, trip minutes, and the pilots.
10. **Hand-offs and timing:** one presenter.
    - **5-minute version:** all 12 slides, about 4:50.
    - **3-minute version:** slides 1, 2, 5, 7, 9, 12.
    - **Backup:** the appendix is open in a second window.
