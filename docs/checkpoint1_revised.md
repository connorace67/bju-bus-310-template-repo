# Checkpoint 1 (Revised): Your Question and Your Data
**BUS 310 · Business Intelligence & Statistics · Final Project · Individual** · Connor Hairgrove

## 1. Analysis track
**City-level revenue comparison.** Compare revenue, trip volume, and fares across the four cities. Ask which markets perform best and what drives the gaps.

## 2. Business question
I will compare total collected revenue, completed-trip volume, and average collected revenue per completed trip across Houston, Los Angeles, New York, and Chicago. Total revenue equals volume times revenue per trip, so I can show how much of each city's gap comes from each part. This tells the business whether a market needs more trips or more revenue per trip, which guides where to place driver supply, marketing, and pricing changes.

**Central question:** Which of the four cities generates the most collected revenue from completed trips, and how much of the gap between cities comes from completed-trip volume versus average collected revenue per trip?

| Element | Answer |
|---|---|
| Metric | Collected revenue per completed trip (successful payments; failed and refunded = $0), with total collected revenue and completed-trip volume |
| Comparison | Houston vs. Los Angeles vs. New York vs. Chicago, by pickup city |
| Decision | Grow each city through more trips (driver supply, rider marketing) or through higher revenue per trip (pricing, longer trips) |

**Business decision it informs:** whether to grow each city by adding trips or by earning more per trip, which sets where driver incentives, marketing budget, and pricing changes go first.

**Unit of analysis:** one completed trip, grouped by pickup city.

## 3. Population of interest
All 16,827 completed trips across the four cities for the full period in the database, airport and non-airport trips alike. Excluded: 2,966 cancelled trips and 207 in-progress trips. The 325 failed and 143 refunded payments stay in the population at $0 collected revenue, with refunds treated as full refunds. Every completed trip has exactly one payment record. This is the whole recorded population, not a sample, so conclusions apply to these four cities in this period.

## 4. Reflection
I went back and forth between comparing cities and studying payment failures. I chose cities because it gives a clear question with measurable results, and payment failures still feed into it through collected revenue. I chose collected revenue over listed fares because a fare earns nothing if the payment fails or is refunded. A first look at the data sharpened my question: New York has the most completed trips but ranks third in revenue. That led me to split each city's gap into a volume part and a per-trip part. The weakest part of my plan is that revenue is not profit; I would need operating-cost data before recommending where to invest most.

## Change log (AI disclosure)
| Section | What changed | Why |
|---|---|---|
| Central question | "explain the differences" became "how much of the gap comes from volume versus revenue per trip" | Revenue = volume × revenue per trip, so each part can be measured |
| Metric / comparison / decision | Added the table and the one-sentence decision | Requested explicitly |
| Population | Added the in-progress exclusion (207) and exact counts | The original only excluded cancelled trips |
| Population | Stated that refunds are treated as full refunds | The database has no partial refund amounts |
| Population | Replaced "I will check missing payments" with the result | Already checked: one payment per completed trip |
| Reflection | Added how the first look at the data changed the question | Shows the real back-and-forth |
