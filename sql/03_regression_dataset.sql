-- =====================================================================
-- 03_regression_dataset.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: One row per completed trip = the modelling dataset for the
--          linear regression (Models A and B).
--
-- TARGET     : collected_revenue  ($ actually collected for the trip)
-- PREDICTORS : city (pickup), distance_km, surge_multiplier
--              All three are known at REQUEST time (distance is quoted
--              up-front - even cancelled trips carry a distance).
--
-- LEAKAGE GUARD: the following columns are deliberately NOT selected,
--   because they are either the answer in disguise or only known after
--   the ride:  total_fare, base_fare, duration_mins, started_at,
--   completed_at, payments.status (as a predictor).
--
-- ORDER BY trip_id makes the row order (and therefore the seeded
-- 80/20 train/test split in Python) exactly reproducible.
-- =====================================================================

-- name: regression_dataset
SELECT t.trip_id,
       l.city,
       t.distance_km,
       t.surge_multiplier,
       CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END AS collected_revenue
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed'
ORDER  BY t.trip_id;
