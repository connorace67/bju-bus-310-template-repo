-- =====================================================================
-- 09_row_flow.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: AGENTS.md rule "After every filter or join, report n and how
--          many rows were dropped." Each block below returns ONE count:
--          the number of rows left after one more filter or join is
--          applied. analysis/analysis.py runs them in order, prints
--          "n before -> n after (dropped k)" for every step, and saves
--          the table to data/row_flow.csv and data/results.json.
--
-- The joins and filters are exactly the ones used by queries/02-05
-- (INNER JOIN locations on pickup_location_id, INNER JOIN payments on
-- trip_id, WHERE status = 'completed' or IN ('completed','cancelled')).
-- All queries are read-only SELECTs. Run in any SQLite client.
-- =====================================================================

-- name: rf_all_trips
-- Starting point: every trip in the database.
SELECT COUNT(*) AS n FROM trips;

-- name: rf_status_breakdown
-- Why rows are dropped by the status filter.
SELECT status, COUNT(*) AS n FROM trips GROUP BY status ORDER BY status;

-- name: rf_completed
-- Filter 1 (revenue population): status = 'completed'.
SELECT COUNT(*) AS n FROM trips WHERE status = 'completed';

-- name: rf_completed_join_locations
-- Join 1: pickup city from locations (INNER JOIN drops trips with no match).
SELECT COUNT(*) AS n
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
WHERE  t.status = 'completed';

-- name: rf_completed_join_payments
-- Join 2: payment row for each trip (INNER JOIN drops trips with no payment
-- and would ADD rows if a trip had two payments).
SELECT COUNT(*) AS n
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed';

-- name: rf_regression_non_null
-- Filter 2 (regression dataset): drop rows with a missing predictor or target.
SELECT COUNT(*) AS n
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed'
  AND  l.city IS NOT NULL
  AND  t.distance_km IS NOT NULL
  AND  t.surge_multiplier IS NOT NULL
  AND  p.amount IS NOT NULL
  AND  p.status IS NOT NULL;

-- name: rf_cancel_population
-- Filter 3 (chi-square: city x cancellation): trips with a final outcome,
-- status IN ('completed','cancelled'); in_progress trips are dropped.
SELECT COUNT(*) AS n FROM trips WHERE status IN ('completed', 'cancelled');

-- name: rf_cancel_join_locations
-- Join 3: pickup city for the cancellation population.
SELECT COUNT(*) AS n
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
WHERE  t.status IN ('completed', 'cancelled');
