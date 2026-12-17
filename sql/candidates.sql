-- Every container that could serve a request:
-- same city, same type, and empty inside the request's time window.
-- Only containers that are empty on or after the run date are considered.
SELECT
    r.request_id,
    r.vendor_id,
    c.container_no,
    c.type,
    c.city,
    c.empty_date,
    r.earliest_date,
    r.latest_date,
    c.home_depot
FROM requests r
JOIN containers c
  ON  c.city = r.city
  AND c.type = r.type
  AND c.empty_date BETWEEN r.earliest_date AND r.latest_date
WHERE c.empty_date >= :run_date
ORDER BY r.earliest_date, r.request_id, c.empty_date;
