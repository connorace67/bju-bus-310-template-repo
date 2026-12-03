-- =====================================================================
-- 00_baseline_queries.sql
-- BUS 310 Final Project · Connor Hairgrove
--
-- PURPOSE: Every query that was run on RideShare.db while the project
-- was being planned (Sessions 1–2, before the final analysis was built),
-- saved word for word so the planning numbers can be re-run and compared
-- with the final analysis. analysis/reconcile_baseline.py runs each block
-- (split on the "-- name:" markers) and checks it against
-- data/results.json and the course reference sheet.
--
-- All queries are read-only SELECTs. Run in any SQLite client.
-- =====================================================================

-- name: B00_instructor_baseline
-- AGENTS.md rule: "Before new work, reproduce the baseline: 16,827
-- completed trips, mean fare $35.93, SD $26.44." This block returns the
-- raw total_fare of every completed trip (one row each). The count, the
-- mean and the sample SD are computed in PYTHON (analysis/analysis.py,
-- section "BASELINE CHECK"), not in SQL.
SELECT trip_id,
       total_fare
FROM   trips
WHERE  status = 'completed'
ORDER  BY trip_id;

-- name: B00_billed_to_collected
-- Bridge from the instructor's billed-fare baseline ($35.93 per trip) to
-- this project's collected revenue ($34.87 per trip): failed and refunded
-- payments collect $0. Plain sums only; per-trip averages are done in Python.
SELECT COUNT(*)                                                       AS completed_trips,
       ROUND(SUM(p.amount), 2)                                        AS billed,
       ROUND(SUM(CASE WHEN p.status = 'failed'   THEN p.amount ELSE 0 END), 2) AS failed,
       ROUND(SUM(CASE WHEN p.status = 'refunded' THEN p.amount ELSE 0 END), 2) AS refunded,
       ROUND(SUM(CASE WHEN p.status = 'success'  THEN p.amount ELSE 0 END), 2) AS collected
FROM   trips t
JOIN   payments p ON p.trip_id = t.trip_id
WHERE  t.status = 'completed';

-- name: B01_table_row_counts
-- Session 1, Prompt 1: size of every table (compared with the course reference sheet)
SELECT 'users' AS tbl, COUNT(*) AS n FROM users
UNION ALL SELECT 'drivers',       COUNT(*) FROM drivers
UNION ALL SELECT 'riders',        COUNT(*) FROM riders
UNION ALL SELECT 'locations',     COUNT(*) FROM locations
UNION ALL SELECT 'trips',         COUNT(*) FROM trips
UNION ALL SELECT 'payments',      COUNT(*) FROM payments
UNION ALL SELECT 'reviews',       COUNT(*) FROM reviews
UNION ALL SELECT 'cancellations', COUNT(*) FROM cancellations;

-- name: B02_trip_status
-- Session 2, Prompt 2: defines the population (completed) and the exclusions
SELECT status, COUNT(*) AS n FROM trips GROUP BY status ORDER BY status;

-- name: B03_payment_status
-- Session 2, Prompt 2: payment outcomes and dollars
SELECT status, COUNT(*) AS n, ROUND(SUM(amount), 2) AS dollars
FROM payments GROUP BY status ORDER BY status;

-- name: B04_completed_missing_payment
-- Session 2, Prompt 2: every completed trip must have a payment (expect 0)
SELECT COUNT(*) AS n
FROM trips t LEFT JOIN payments p ON p.trip_id = t.trip_id
WHERE t.status = 'completed' AND p.trip_id IS NULL;

-- name: B05_duplicate_payments
-- Session 2, Prompt 2: no trip should have two payment rows (expect 0)
SELECT COUNT(*) AS n FROM (
  SELECT trip_id FROM payments GROUP BY trip_id HAVING COUNT(*) > 1
);

-- name: B06_city_revenue
-- Session 2, Prompt 2: THE BASELINE — collected revenue by pickup city
SELECT l.city,
       COUNT(*) AS completed_trips,
       ROUND(SUM(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END), 2) AS collected_revenue,
       ROUND(AVG(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END), 2) AS avg_per_trip
FROM trips t
JOIN locations l ON l.location_id = t.pickup_location_id
LEFT JOIN payments p ON p.trip_id = t.trip_id
WHERE t.status = 'completed'
GROUP BY l.city ORDER BY collected_revenue DESC;

-- name: B07_city_drivers
-- Session 2, Prompt 6: distance, fare per km, surge, airport share by city
SELECT l.city,
       ROUND(AVG(t.distance_km), 2)              AS avg_km,
       ROUND(AVG(t.total_fare / t.distance_km), 2) AS avg_fare_per_km,
       ROUND(AVG(t.surge_multiplier), 3)         AS avg_surge,
       ROUND(AVG(l.zone_type = 'airport'), 3)    AS airport_share
FROM trips t JOIN locations l ON l.location_id = t.pickup_location_id
WHERE t.status = 'completed'
GROUP BY l.city ORDER BY l.city;

-- name: B08_payment_failure_by_city
-- Session 2, Prompt 7: failed + refunded by city
SELECT l.city,
       COUNT(*)                                     AS completed_trips,
       SUM(p.status <> 'success')                   AS failed_or_refunded,
       ROUND(100.0 * AVG(p.status <> 'success'), 2) AS fail_rate_pct,
       ROUND(SUM(CASE WHEN p.status <> 'success' THEN t.total_fare END), 0) AS fare_lost
FROM trips t
JOIN locations l ON l.location_id = t.pickup_location_id
JOIN payments  p ON p.trip_id = t.trip_id
WHERE t.status = 'completed'
GROUP BY l.city ORDER BY l.city;

-- name: B09_cancellation_by_city
-- Session 2, Prompt 8: cancellation rate by city, with and without surge
SELECT l.city,
       COUNT(*)                                      AS requests,
       SUM(t.status = 'cancelled')                   AS cancelled,
       ROUND(100.0 * AVG(t.status = 'cancelled'), 2) AS cancel_rate_pct,
       ROUND(100.0 * AVG(CASE WHEN t.surge_multiplier > 1 THEN t.status = 'cancelled' END), 2) AS cancel_rate_surge,
       ROUND(100.0 * AVG(CASE WHEN t.surge_multiplier = 1 THEN t.status = 'cancelled' END), 2) AS cancel_rate_no_surge
FROM trips t
JOIN locations l ON l.location_id = t.pickup_location_id
WHERE t.status IN ('completed', 'cancelled')
GROUP BY l.city ORDER BY l.city;

-- name: B10_reference_sheet_patterns
-- Reference sheet claims: ~15% cancelled; 70% by riders / 30% by drivers; ~60% of completed trips reviewed
SELECT
  ROUND(100.0 * (SELECT COUNT(*) FROM trips WHERE status = 'cancelled') / (SELECT COUNT(*) FROM trips), 2) AS pct_cancelled,
  ROUND(100.0 * (SELECT COUNT(*) FROM cancellations WHERE cancelled_by = 'rider') / (SELECT COUNT(*) FROM cancellations), 2) AS pct_cancelled_by_rider,
  ROUND(100.0 * (SELECT COUNT(DISTINCT r.trip_id) FROM reviews r JOIN trips t ON t.trip_id = r.trip_id WHERE t.status = 'completed')
              / (SELECT COUNT(*) FROM trips WHERE status = 'completed'), 2) AS pct_completed_reviewed,
  ROUND(100.0 * (SELECT COUNT(*) FROM payments WHERE status <> 'success') / (SELECT COUNT(*) FROM payments), 2) AS pct_payments_failed_or_refunded,
  (SELECT MIN(surge_multiplier) FROM trips) AS min_surge,
  (SELECT MAX(surge_multiplier) FROM trips) AS max_surge;
