-- =====================================================================
-- 02_city_revenue.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: The descriptive answer to the central question. One row per
--          city (pickup city) with completed-trip volume and collected
--          revenue.
--
-- DEFINITIONS
--   population         : trips.status = 'completed'
--   collected_revenue  : payments.amount when payments.status = 'success',
--                        otherwise 0 (failed and refunded collect $0)
--   city               : city of the PICKUP location
-- =====================================================================

-- name: city_revenue
SELECT l.city,
       COUNT(*)                                                         AS completed_trips,
       ROUND(SUM(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END), 2)
                                                                        AS total_collected_revenue,
       ROUND(AVG(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END), 4)
                                                                        AS avg_collected_per_trip,
       ROUND(SUM(p.amount), 2)                                          AS total_billed,
       SUM(p.status <> 'success')                                       AS n_failed_or_refunded,
       ROUND(AVG(t.distance_km), 4)                                     AS avg_distance_km,
       ROUND(AVG(t.surge_multiplier), 4)                                AS avg_surge
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed'
GROUP  BY l.city
ORDER  BY total_collected_revenue DESC;

-- name: revenue_by_distance_band
-- Same-length trips compared across cities. If cities share one price
-- list, revenue per trip should line up within each distance band.
SELECT l.city,
       CASE WHEN t.distance_km >= 40 THEN 40
            ELSE CAST(t.distance_km / 5 AS INTEGER) * 5 END             AS band_start_km,
       CASE WHEN t.distance_km >= 40 THEN '40+'
            ELSE (CAST(t.distance_km / 5 AS INTEGER) * 5) || '-'
                 || (CAST(t.distance_km / 5 AS INTEGER) * 5 + 5) END   AS distance_band_km,
       COUNT(*)                                                         AS completed_trips,
       ROUND(AVG(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END), 4)
                                                                        AS avg_collected_per_trip
FROM   trips t
JOIN   locations l ON l.location_id = t.pickup_location_id
JOIN   payments  p ON p.trip_id     = t.trip_id
WHERE  t.status = 'completed'
GROUP  BY l.city, band_start_km
ORDER  BY l.city, band_start_km;
