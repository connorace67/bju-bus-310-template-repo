-- =====================================================================
-- 01_population_checks.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Confirm the analysis population and the data assumptions
--          BEFORE any statistics are run. Every query here is read-only
--          and can be pasted into any SQLite client (DB Browser, the
--          sqlite3 shell, DBeaver, ...).
--
-- HOW PYTHON USES THIS FILE: analysis.py splits the file on the
--          "name:" markers (lines starting with dash-dash name) and runs each block, so this file is the
--          single source of truth for the SQL.
-- =====================================================================

-- name: trip_status_counts
-- How many trips are in each status? We expect completed = 16,827,
-- cancelled = 2,966 and in_progress = 207. Only "completed" trips are
-- in the revenue population.
SELECT status,
       COUNT(*) AS n_trips
FROM   trips
GROUP  BY status
ORDER  BY n_trips DESC;

-- name: payments_per_completed_trip
-- Every completed trip should have exactly ONE payment row, otherwise a
-- JOIN to payments would double-count revenue.
SELECT COUNT(*)                   AS completed_trips,
       COUNT(p.payment_id)        AS payment_rows,
       COUNT(DISTINCT p.trip_id)  AS trips_with_payment,
       SUM(p.payment_id IS NULL)  AS trips_missing_payment
FROM   trips t
LEFT JOIN payments p ON p.trip_id = t.trip_id
WHERE  t.status = 'completed';

-- name: payments_on_non_completed_trips
-- Cancelled and in-progress trips should have NO payment rows.
SELECT t.status,
       COUNT(p.payment_id) AS payment_rows
FROM   trips t
LEFT JOIN payments p ON p.trip_id = t.trip_id
WHERE  t.status <> 'completed'
GROUP  BY t.status;

-- name: payment_status_completed
-- Payment outcomes among completed trips. Only 'success' counts as
-- collected revenue; 'failed' and 'refunded' are treated as $0
-- (refunds are assumed to be full refunds).
SELECT p.status                     AS payment_status,
       COUNT(*)                     AS n_payments,
       ROUND(SUM(p.amount), 2)      AS amount_billed,
       SUM(ABS(p.amount - t.total_fare) > 0.01) AS n_amount_differs_from_fare
FROM   trips t
JOIN   payments p ON p.trip_id = t.trip_id
WHERE  t.status = 'completed'
GROUP  BY p.status
ORDER  BY n_payments DESC;

-- name: cancellation_rows_match
-- Every cancelled trip should have one row in the cancellations table.
SELECT (SELECT COUNT(*) FROM trips WHERE status = 'cancelled')        AS cancelled_trips,
       (SELECT COUNT(*) FROM cancellations)                           AS cancellation_rows,
       (SELECT COUNT(DISTINCT trip_id) FROM cancellations)            AS distinct_cancelled_trip_ids;

-- name: location_integrity
-- Every pickup must map to a known location (and therefore a city), and
-- we check whether any trip crosses city lines (pickup city <> dropoff city).
SELECT SUM(pu.location_id IS NULL)                           AS pickups_without_location,
       SUM(pu.city <> dr.city)                               AS cross_city_trips,
       COUNT(DISTINCT pu.city)                               AS n_cities
FROM   trips t
LEFT JOIN locations pu ON pu.location_id = t.pickup_location_id
LEFT JOIN locations dr ON dr.location_id = t.dropoff_location_id;

-- name: predictor_nulls
-- The regression predictors must have no missing values.
SELECT status,
       SUM(distance_km IS NULL)       AS null_distance,
       SUM(surge_multiplier IS NULL)  AS null_surge,
       ROUND(AVG(distance_km), 2)     AS avg_distance_km,
       MIN(surge_multiplier)          AS min_surge,
       MAX(surge_multiplier)          AS max_surge
FROM   trips
GROUP  BY status;

-- name: date_range
-- Time window covered by the data.
SELECT MIN(requested_at) AS first_request,
       MAX(requested_at) AS last_request
FROM   trips;
