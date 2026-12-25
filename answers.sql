-- MySQL 8.0+ | Run mysql/schema.sql, import the four CSVs, then run
-- mysql/prepare.sql and this file in the same Workbench session.

-- Q1. Delivered orders over all 16 weeks
SELECT COUNT(*) AS delivered FROM z_delivered;

-- Q2. Net GMV by city since launch
SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv_inr,
       RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank
FROM z_post
GROUP BY city
ORDER BY city_rank;

-- Q3. Percentage of deliveries placed at night
SELECT ROUND(100.000000 * SUM(CASE WHEN band='Night' THEN 1 ELSE 0 END)
             / COUNT(*),8) AS night_pct
FROM z_post;

-- Q4. Average gross basket
SELECT band, ROUND(AVG(CAST(gmv AS DECIMAL(18,8))),8) AS aov
FROM z_post GROUP BY band ORDER BY band;

-- Q5. Delivered within the promise, including exact equality
SELECT band, ROUND(100.000000 * SUM(on_time)/COUNT(*),8) AS on_time_pct
FROM z_post GROUP BY band ORDER BY band;

-- Q6. Total contribution divided by deliveries, with every shift charged
SELECT band,
       ROUND((SUM(variable_cm) -
              CASE WHEN band='Night' THEN (SELECT SUM(fixed_cost) FROM z_fixed)
                   ELSE 0 END) / COUNT(*),8) AS cm_per_order
FROM z_post
GROUP BY band ORDER BY band;

-- Q7. Lowest night contribution per order
SELECT p.city, ROUND((SUM(p.variable_cm)-f.fixed_cost)/COUNT(*),8) AS cm_per_order
FROM z_post AS p
JOIN z_fixed AS f ON p.city=f.city
WHERE p.band='Night'
GROUP BY p.city,f.fixed_cost
ORDER BY cm_per_order ASC
LIMIT 1;

-- Q8. Among customers with one or more nights, how many bought again?
SELECT ROUND(100.000000 * SUM(CASE WHEN n>=2 THEN 1 ELSE 0 END)
             / COUNT(*),8) AS repeat_pct
FROM z_users
WHERE n>0;

-- Q9. Share of gross basket value refunded
SELECT band, ROUND(100.000000 * SUM(refund)/NULLIF(SUM(gmv),0),8) AS refund_pct
FROM z_post GROUP BY band ORDER BY band;

-- Q10. Extra event rows, including copies of refund events
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates FROM orders;

-- Q11. Raw UTC timestamps, before deduplication
SELECT COUNT(*) AS utc_rows FROM orders WHERE RIGHT(TRIM(created_at),1)='Z';

-- Q12. Orders per assigned customer. Keep zeros and round only after calculating lift.
WITH rates AS (
    SELECT AVG(CASE WHEN experiment_group='free_delivery'
                    THEN CAST(n AS DECIMAL(18,10)) END) AS free_rate,
           AVG(CASE WHEN experiment_group='control'
                    THEN CAST(n AS DECIMAL(18,10)) END) AS paid_rate
    FROM z_users
)
SELECT ROUND(free_rate,8) AS free_orders_per_user,
       ROUND(paid_rate,8) AS control_orders_per_user,
       ROUND(100*(free_rate/NULLIF(paid_rate,0)-1),8) AS lift_pct
FROM rates;