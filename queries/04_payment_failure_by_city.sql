-- =====================================================================
-- 04_payment_failure_by_city.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Contingency table for Chi-square test #1:
--          Is payment failure independent of city?
--
-- POPULATION : completed trips only
-- OUTCOME    : payment_failed = 1 if payments.status IN ('failed','refunded')
--              (both collect $0), else 0
-- =====================================================================

-- name: payment_failure_by_city
SELECT l.city,
       SUM(p.status = 'success')                 AS n_success,
       SUM(p.status IN ('failed', 'refunded'))   AS n_failed_or_refunded,
       SUM(p.status = 'failed')                  AS n_failed,
       SUM(p.status = 'refunded')                AS n_refunded,
       COUNT(*)                                  AS n_completed
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed'
GROUP  BY l.city
ORDER  BY l.city;
