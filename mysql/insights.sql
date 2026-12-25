-- Three additional analyses. Run after mysql/prepare.sql in the same session.
-- A. Count customers once per active week. Generate only observable follow-up.
WITH RECURSIVE ages AS (
  SELECT 0 AS age
  UNION ALL SELECT age+1 FROM ages WHERE age<7
), visits AS (
  SELECT DISTINCT customer_id, FLOOR(DATEDIFF(shift_date,'2026-09-28')/7)+1 AS wk
  FROM z_post WHERE band='Night'
), marked AS (
  SELECT customer_id,wk,MIN(wk) OVER(PARTITION BY customer_id) AS first_wk FROM visits
)
SELECT first_wk,age,COUNT(DISTINCT customer_id) AS cohort_size,
       SUM(wk=first_wk+age) AS active_buyers,
       100.000000*SUM(wk=first_wk+age)/COUNT(DISTINCT customer_id) AS retention_pct
FROM marked JOIN ages ON first_wk+age<=8
GROUP BY first_wk,age ORDER BY first_wk,age;

-- B. Segments in order: no night purchase, single, same-week repeat, 2-3 weeks, 4+ weeks.
WITH behavior AS (
  SELECT a.customer_id,COUNT(p.order_id) AS n,
         COUNT(DISTINCT FLOOR(DATEDIFF(p.shift_date,'2026-09-28')/7)) AS weeks_active,
         COALESCE(SUM(p.gmv),0) AS basket
  FROM experiment_assignment a LEFT JOIN z_post p
    ON a.customer_id=p.customer_id AND p.band='Night'
  GROUP BY a.customer_id
), labeled AS (
  SELECT *,CASE WHEN n=0 THEN 0 WHEN n=1 THEN 1 WHEN weeks_active=1 THEN 2
                WHEN weeks_active<=3 THEN 3 ELSE 4 END AS segment_id
  FROM behavior
)
SELECT segment_id,COUNT(*) AS people,SUM(n) AS orders_placed,SUM(basket) AS gmv
FROM labeled GROUP BY segment_id ORDER BY segment_id;

-- C. Count all scheduled shifts, including idle dates. Charge each shift once.
WITH per_shift AS (
  SELECT s.city,s.store_id,s.dt,COUNT(p.order_id) AS orders_placed,
         COALESCE(SUM(p.variable_cm),0)-2300 AS contribution
  FROM z_shifts s LEFT JOIN z_post p
    ON p.store_id=s.store_id AND p.shift_date=s.dt AND p.band='Night'
  GROUP BY s.city,s.store_id,s.dt
), totals AS (
  SELECT city,store_id,SUM(orders_placed) AS n,SUM(contribution) AS cm
  FROM per_shift GROUP BY city,store_id
)
SELECT RANK() OVER(ORDER BY cm DESC) AS position_no,city,store_id,n,cm,
       cm/NULLIF(n,0) AS cm_per_order
FROM totals ORDER BY position_no,store_id;
