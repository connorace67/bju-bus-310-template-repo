-- =====================================================================
-- 08_route_distance_check.sql
-- BUS 310 Final Project  |  RideShare city revenue analysis
-- ---------------------------------------------------------------------
-- PURPOSE: Show that distance_km behaves like an UP-FRONT route estimate
--          (so it is a fair, non-leaky predictor). We pull the pickup and
--          dropoff coordinates; Python computes the straight-line
--          (haversine) distance and its correlation with distance_km.
-- POPULATION: all trips (the quote exists before the trip is completed).
-- =====================================================================

-- name: route_coordinates
SELECT t.trip_id,
       t.distance_km,
       pu.latitude  AS pickup_lat,
       pu.longitude AS pickup_lon,
       dr.latitude  AS dropoff_lat,
       dr.longitude AS dropoff_lon
FROM   trips t
JOIN   locations pu ON pu.location_id = t.pickup_location_id
JOIN   locations dr ON dr.location_id = t.dropoff_location_id
ORDER  BY t.trip_id;
