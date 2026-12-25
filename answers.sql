-- Q1
SELECT count(*) AS delivered FROM d;

-- Q2
SELECT city, round(sum(net),2) AS net_gmv, rank() OVER(ORDER BY sum(net) DESC) AS city_rank FROM post GROUP BY city ORDER BY city_rank;

-- Q3
SELECT 100.0*count(*) FILTER(WHERE band='Night')/count(*) AS night_pct FROM post;

-- Q4
SELECT band, avg(gmv) AS aov FROM post GROUP BY band ORDER BY band;

-- Q5
SELECT band, 100*avg(ontime) AS on_time_pct FROM post GROUP BY band ORDER BY band;

-- Q6
SELECT band, avg(cm) AS contribution FROM post GROUP BY band ORDER BY band;

-- Q7
SELECT city, avg(cm) AS margin FROM nights GROUP BY city ORDER BY margin LIMIT 1;

-- Q8
SELECT 100.0*count(*) FILTER(WHERE n>=2)/count(*) AS repeat_pct FROM users WHERE n>0;

-- Q9
SELECT band, 100*sum(refund)/sum(gmv) AS refund_pct FROM post GROUP BY band ORDER BY band;

-- Q10
SELECT count(*)-count(DISTINCT order_id) AS duplicates FROM raw;

-- Q11
SELECT count(*) AS utc_count FROM raw WHERE right(created_at,1)='Z';

-- Q12
WITH a AS (SELECT avg(n) FILTER(WHERE experiment_group='free_delivery') AS waived, avg(n) FILTER(WHERE experiment_group='control') AS paid FROM users) SELECT *,100*(waived/paid-1) AS lift_pct FROM a;