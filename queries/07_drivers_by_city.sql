-- =====================================================================
-- 07_drivers_by_city.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Explain the VOLUME side of the revenue gap. If completed-trip
--          volume simply tracks how many drivers work in each city, the
--          volume effect is a supply (fleet size) story.
--
-- PRIVACY: only COUNTS and the users.city column are read - no names,
--          e-mails or phone numbers are selected.
-- =====================================================================

-- name: drivers_by_city
-- active_drivers     = distinct drivers who completed >= 1 trip from that pickup city
-- registered_drivers = driver accounts whose home city (users.city) is that city
--                      (includes drivers flagged inactive)
WITH served AS (
    SELECT l.city,
           COUNT(DISTINCT t.driver_id) AS active_drivers,
           COUNT(*)                    AS completed_trips
    FROM   trips t
    JOIN   locations l ON l.location_id = t.pickup_location_id
    WHERE  t.status = 'completed'
    GROUP  BY l.city
),
registered AS (
    SELECT u.city,
           COUNT(*)          AS registered_drivers,
           SUM(d.is_active)  AS flagged_active
    FROM   drivers d
    JOIN   users   u ON u.user_id = d.user_id
    GROUP  BY u.city
)
SELECT s.city,
       r.registered_drivers,
       r.flagged_active,
       s.active_drivers,
       s.completed_trips,
       ROUND(1.0 * s.completed_trips / s.active_drivers, 2)      AS trips_per_active_driver,
       ROUND(1.0 * s.completed_trips / r.registered_drivers, 2)  AS trips_per_registered_driver
FROM   served s
JOIN   registered r ON r.city = s.city
ORDER  BY s.completed_trips DESC;

-- name: drivers_serving_multiple_cities
-- Sanity check: does any driver pick up in more than one city?
SELECT COUNT(*) AS drivers_in_more_than_one_city
FROM  (SELECT t.driver_id
       FROM   trips t
       JOIN   locations l ON l.location_id = t.pickup_location_id
       GROUP  BY t.driver_id
       HAVING COUNT(DISTINCT l.city) > 1);
