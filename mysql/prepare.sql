USE zippto_practice_v11;

-- A. Confirm the CSV import before analysis.
SELECT (SELECT COUNT(*) FROM orders) AS raw_rows,
       (SELECT COUNT(*) FROM stores) AS stores_loaded,
       (SELECT COUNT(*) FROM cost_rider_by_hour) AS hours_loaded,
       (SELECT COUNT(*) FROM experiment_assignment) AS assigned_users;
-- Expected 340249, 28, 24, 42000.

-- B. Normalize timestamps before deriving dates. Keep all raw rows for Q10 and Q11.
CREATE TEMPORARY TABLE z_events AS
SELECT DISTINCT o.order_id, o.customer_id, o.store_id, o.rider_id,
       s.city, o.status, o.gmv, o.discount, o.delivery_fee, o.promo_code,
       o.promised_minutes, o.delivered_minutes, LOWER(TRIM(o.is_test)) AS test_flag,
       CASE WHEN RIGHT(TRIM(o.created_at),1)='Z'
            THEN DATE_ADD(STR_TO_DATE(LEFT(TRIM(o.created_at),19),
                                      '%Y-%m-%dT%H:%i:%s'), INTERVAL 330 MINUTE)
            ELSE STR_TO_DATE(LEFT(TRIM(o.created_at),19),'%Y-%m-%d %H:%i:%s')
       END AS placed_ist
FROM orders AS o
LEFT JOIN stores AS s ON o.store_id=s.store_id;

-- This unique index deliberately stops conflicting order IDs.
-- Differences only in source label, timestamp notation or raw city have been removed.
CREATE UNIQUE INDEX idx_event ON z_events(order_id);
SELECT COUNT(*) AS distinct_events, COUNT(*)-COUNT(placed_ist) AS invalid_dates,
       COUNT(*)-COUNT(city) AS unknown_stores
FROM z_events;
-- Expect 336547, 0, 0. Stop if any check fails.

-- C. Keep one row per sale. Refunds reduce net GMV and do not add orders.
CREATE TEMPORARY TABLE z_refunds AS
SELECT CAST(REGEXP_REPLACE(order_id,'-R$','') AS CHAR(40)) AS parent_id, SUM(-gmv) AS refund
FROM z_events
WHERE status='REFUNDED' AND test_flag IN ('false','0')
GROUP BY REGEXP_REPLACE(order_id,'-R$','');
CREATE INDEX idx_parent ON z_refunds(parent_id);

CREATE TEMPORARY TABLE z_delivered AS
SELECT e.order_id, e.customer_id, e.store_id, e.city, e.placed_ist,
       e.gmv, e.discount, e.delivery_fee, COALESCE(r.refund,0) AS refund,
       e.gmv-COALESCE(r.refund,0) AS net_gmv,
       CASE WHEN CAST(e.delivered_minutes AS DECIMAL(10,2))
              <= CAST(e.promised_minutes AS DECIMAL(10,2)) THEN 1 ELSE 0 END AS on_time
FROM z_events AS e
LEFT JOIN z_refunds AS r ON e.order_id=r.parent_id
WHERE e.status='DELIVERED' AND e.test_flag IN ('false','0');

-- D. All times refer to placement in IST. 04:00 belongs to Day.
-- Per cost_sheet.json, revenue uses the discounted gross basket.
CREATE TEMPORARY TABLE z_post AS
SELECT d.*, DATE(d.placed_ist) AS shift_date,
       CASE WHEN HOUR(d.placed_ist)<4 THEN 'Night' ELSE 'Day' END AS band,
       0.22*(d.gmv-d.discount)+d.delivery_fee
         -c.rider_cost_per_order-7.00 AS variable_cm
FROM z_delivered AS d
JOIN cost_rider_by_hour AS c ON HOUR(d.placed_ist)=c.`hour`
WHERE d.placed_ist >= '2026-09-28 00:00:00';
CREATE INDEX idx_shift ON z_post(store_id,shift_date,band);
CREATE INDEX idx_user ON z_post(customer_id,band);

-- E. Materialize all 16 x 56 shifts, including empty ones.
CREATE TEMPORARY TABLE z_shifts AS
WITH RECURSIVE calendar AS (
    SELECT DATE('2026-09-28') AS dt
    UNION ALL
    SELECT DATE_ADD(dt,INTERVAL 1 DAY) FROM calendar WHERE dt<'2026-11-22'
)
SELECT s.store_id,s.city,c.dt,COUNT(p.order_id) AS deliveries
FROM stores AS s CROSS JOIN calendar AS c
LEFT JOIN z_post AS p ON p.store_id=s.store_id
    AND p.shift_date=c.dt AND p.band='Night'
WHERE LOWER(TRIM(s.night_enabled)) IN ('true','1')
GROUP BY s.store_id,s.city,c.dt;

SELECT COUNT(*) AS shifts, SUM(deliveries=0) AS idle_shifts,
       SUM(deliveries) AS night_orders, COUNT(*)*2300 AS staffing
FROM z_shifts;
-- Expect 896, 0, 29343, 2060800.

-- City and network totals allow full fixed cost to enter Q6 and Q7 once.
-- This is equivalent to allocating the charge to each store-date's orders
-- for these aggregate results and also includes stores with no orders.
CREATE TEMPORARY TABLE z_fixed AS
SELECT city, COUNT(*)*2300.00 AS fixed_cost
FROM z_shifts GROUP BY city;

-- F. Count nights per assigned customer, keeping customers with zero purchases.
CREATE TEMPORARY TABLE z_users AS
SELECT a.customer_id,a.experiment_group,COUNT(p.order_id) AS n
FROM experiment_assignment AS a
LEFT JOIN z_post AS p ON a.customer_id=p.customer_id AND p.band='Night'
GROUP BY a.customer_id,a.experiment_group;

SELECT COUNT(*) AS assigned_users, SUM(n) AS night_orders,
       SUM(n>0) AS buyers, SUM(n>=2) AS repeat_buyers FROM z_users;
-- Expect 42000, 29343, 8968, 7687.