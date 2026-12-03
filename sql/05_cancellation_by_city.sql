-- =====================================================================
-- 05_cancellation_by_city.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Contingency table for Chi-square test #2:
--          Is trip cancellation independent of city?
--
-- POPULATION : trips with a final outcome: status IN ('completed','cancelled')
--              (in_progress trips have no outcome yet, so they are excluded)
-- =====================================================================

-- name: cancellation_by_city
SELECT l.city,
       SUM(t.status = 'completed')  AS n_completed,
       SUM(t.status = 'cancelled')  AS n_cancelled,
       COUNT(*)                     AS n_requests
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
WHERE  t.status IN ('completed', 'cancelled')
GROUP  BY l.city
ORDER  BY l.city;

-- name: cancellations_by_party
-- Context only (not part of the test): who cancelled, by city.
SELECT l.city,
       c.cancelled_by,
       COUNT(*) AS n_cancelled
FROM   cancellations c
JOIN   trips     t ON t.trip_id     = c.trip_id
JOIN   locations l ON l.location_id = t.pickup_location_id
GROUP  BY l.city, c.cancelled_by
ORDER  BY l.city, c.cancelled_by;
