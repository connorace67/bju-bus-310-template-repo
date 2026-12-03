-- =====================================================================
-- 06_fare_formula_check.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Test whether the cities PRICE trips differently.
--
-- HYPOTHESISED FORMULA (found by the independent Devil's Advocate review):
--     base_fare  = 2.50 + 1.10 * distance_km + 0.20 * duration_mins
--     total_fare = base_fare * surge_multiplier
-- If every trip in every city matches to within rounding (half a cent),
-- the cities share ONE price list, so any revenue-per-trip difference must
-- come from WHAT trips are taken (distance, duration, surge), not from a
-- city charging more per km.
--
-- All trips are checked (completed, cancelled and in_progress all carry
-- a quoted fare).
-- =====================================================================

-- name: fare_formula_check
SELECT l.city,
       COUNT(*)                                                                    AS n_trips,
       SUM(ABS(t.base_fare - (2.50 + 1.10 * t.distance_km + 0.20 * t.duration_mins)) > 0.011)
                                                                                   AS base_fare_mismatches,
       ROUND(MAX(ABS(t.base_fare - (2.50 + 1.10 * t.distance_km + 0.20 * t.duration_mins))), 4)
                                                                                   AS max_base_fare_error,
       SUM(ABS(t.total_fare - t.base_fare * t.surge_multiplier) > 0.011)           AS total_fare_mismatches,
       ROUND(MAX(ABS(t.total_fare - t.base_fare * t.surge_multiplier)), 4)         AS max_total_fare_error
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
GROUP  BY l.city
ORDER  BY l.city;
