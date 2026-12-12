-- name: jobs_by_year
SELECT strftime('%Y', created) AS year, job_type, COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (
             PARTITION BY strftime('%Y', created)), 1) AS pct_of_year
FROM work_orders
GROUP BY year, job_type
ORDER BY year, job_type;

-- name: completion_days
SELECT job_type, location, COUNT(*) AS finished_orders,
       ROUND(AVG(julianday(finished) - julianday(created)), 1) AS avg_days
FROM work_orders
WHERE finished IS NOT NULL
GROUP BY job_type, location
ORDER BY job_type, avg_days DESC;

-- name: repeat_vehicles
WITH visits AS (
  SELECT vehicle_id, COUNT(*) AS orders,
         SUM(CASE WHEN job_type = 'REPAIR' THEN 1 ELSE 0 END) AS repairs
  FROM work_orders
  GROUP BY vehicle_id
)
SELECT RANK() OVER (ORDER BY repairs DESC) AS repair_rank,
       vehicle_id, orders, repairs
FROM visits
ORDER BY repair_rank, vehicle_id
LIMIT 20;

-- name: pm_overdue
SELECT strftime('%Y', due) AS year, COUNT(*) AS finished_pm,
       SUM(CASE WHEN finished > due THEN 1 ELSE 0 END) AS late,
       ROUND(100.0 * SUM(CASE WHEN finished > due THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS late_pct
FROM work_orders
WHERE job_type = 'PM' AND finished IS NOT NULL AND due IS NOT NULL
GROUP BY year
ORDER BY year;

-- name: unfinished_orders
SELECT status, job_type, COUNT(*) AS orders
FROM work_orders
WHERE finished IS NULL
GROUP BY status, job_type
ORDER BY orders DESC;

-- name: demand_per_vehicle
SELECT strftime('%Y', created) AS year, job_type, COUNT(*) AS orders,
       COUNT(DISTINCT vehicle_id) AS vehicles,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT vehicle_id), 2) AS orders_per_vehicle
FROM work_orders
GROUP BY year, job_type
ORDER BY year, job_type;

-- name: monthly_demand
WITH monthly AS (
  SELECT strftime('%Y-%m', created) AS month, COUNT(*) AS orders
  FROM work_orders
  GROUP BY month
)
SELECT month, orders,
       ROUND(AVG(orders) OVER (
             ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1)
             AS avg_last_3_records
FROM monthly
ORDER BY month;

-- name: repeat_repairs_30_days
WITH repairs AS (
  SELECT vehicle_id, location, created,
         LAG(created) OVER (PARTITION BY vehicle_id ORDER BY created) AS previous
  FROM work_orders
  WHERE job_type = 'REPAIR'
)
SELECT location, COUNT(*) AS repairs,
       SUM(CASE WHEN julianday(created) - julianday(previous) <= 30
                THEN 1 ELSE 0 END) AS within_30_days
FROM repairs
GROUP BY location
ORDER BY within_30_days DESC;

-- name: data_quality
SELECT strftime('%Y', created) AS year, COUNT(*) AS orders,
       SUM(finished IS NULL) AS missing_finish_date,
       SUM(due IS NULL) AS missing_due_date,
       SUM(location IS NULL) AS missing_location
FROM work_orders
GROUP BY year
ORDER BY year;

-- name: tire_shop_demand
SELECT strftime('%Y', created) AS year, job_type, COUNT(*) AS orders,
       COUNT(DISTINCT vehicle_id) AS vehicles
FROM work_orders
WHERE location = 'TIRE SHOP'
GROUP BY year, job_type
ORDER BY year, job_type;

-- name: late_pm_by_location
SELECT location, COUNT(*) AS finished_pm,
       SUM(finished > due) AS late,
       ROUND(100.0 * SUM(finished > due) / COUNT(*), 1) AS late_pct
FROM work_orders
WHERE job_type = 'PM' AND finished IS NOT NULL AND due IS NOT NULL
GROUP BY location
HAVING COUNT(*) >= 30
ORDER BY late_pct DESC;

-- name: late_pm_delay_bands
SELECT CASE WHEN julianday(finished) - julianday(due) <= 3 THEN '1-3 days'
            WHEN julianday(finished) - julianday(due) <= 14 THEN '4-14 days'
            ELSE 'over 14 days' END AS days_late,
       COUNT(*) AS orders
FROM work_orders
WHERE job_type = 'PM' AND finished > due
GROUP BY days_late
ORDER BY MIN(julianday(finished) - julianday(due));

-- name: tire_shop_completion
SELECT strftime('%Y', created) AS year, COUNT(*) AS finished_orders,
       ROUND(AVG(julianday(finished) - julianday(created)), 1) AS avg_days
FROM work_orders
WHERE location = 'TIRE SHOP' AND finished IS NOT NULL
GROUP BY year
ORDER BY year;
