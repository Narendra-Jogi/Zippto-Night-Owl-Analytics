**NARENDRA JOGI  /  INDIA AI OPEN  /  DATA ANALYST • BUILD**

## CFO memo  |  Stop blanket waivers. Test paid nights in Bengaluru.

**Decision requested**  Freeze expansion. Keep one paid pilot in Bengaluru and test Mumbai’s SMUM02 separately. Rework the staffing model before committing to further nights in Hyderabad or Gurugram.

**1 · The current network loses ₹6.32 lakh in eight weeks.** Each night delivery left ₹48.71 after goods, rider and packaging economics. Staffing absorbed ₹70.23. Only SBEN01 earned a surplus, just ₹637 over 56 shifts.

**2 · Free delivery bought orders at a loss.** The waiver increased night frequency by 14.85% while reducing contribution before staffing by ₹12.48 per assigned customer. The 95% interval implies a loss of ₹10.80 to ₹14.16. By week eight the frequency advantage had almost disappeared.

**3 · Pricing cannot rescue every market.** Even at ₹25 on every order and unchanged demand, the network would still lose ₹2.38 lakh. Bengaluru could absorb an 18% volume decline. Hyderabad needs 62% more volume at the same mix.

**Risk and next decision**  Customers may shift to daytime or nearby stores. Randomize matched catchments to paid nights or midnight closure for eight weeks. Track all-day contribution per eligible customer, cancellations and on-time delivery. Expand only if contribution improves with a positive lower confidence bound and service holds. The original trial tested the fee only.

## Where a paid shift can work

For each store, replace the observed fee with ₹25 and hold merchandise mix, rider rates and staffing constant. Divide fixed expense by this projected variable contribution. The result is the share of current orders needed to break even. Values above 100% require growth.

| Market | Night orders | Actual CM/order | Volume needed | CM at 90% retention |
| --- | --- | --- | --- | --- |
| Bengaluru | 10070 | -1.77 | 81.7% | 52573 |
| Mumbai | 8973 | -9.41 | 93.1% | -17114 |
| Gurugram | 5239 | -50.65 | 160.4% | -226147 |
| Hyderabad | 5061 | -52.14 | 162.2% | -229289 |

At 90% retention, all four Bengaluru stores and only SMUM02 in Mumbai cover staffing. SMUM02 needs 88.2%. The other Mumbai sites need 93.8% to 96.7%. This scenario assumes customers who leave have average baskets. It is a threshold calculation, not a demand prediction.

### Contribution bridge · ₹ per delivery

| City | Shift | Basket | Discount | Fee | Revenue | Rider | Pack | Store | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | Night | 477.32 | 10.74 | 11.75 | 114.39 | 58.00 | 7.00 | 51.16 | -1.77 |
| Bengaluru | Day | 574.42 | 11.70 | 15.00 | 138.80 | 34.81 | 7.00 | 0.00 | 96.98 |
| Mumbai | Night | 472.94 | 10.77 | 11.33 | 113.01 | 58.00 | 7.00 | 57.42 | -9.41 |
| Mumbai | Day | 575.08 | 11.62 | 15.00 | 138.96 | 34.82 | 7.00 | 0.00 | 97.14 |
| Gurugram | Night | 471.39 | 10.92 | 11.38 | 112.68 | 58.00 | 7.00 | 98.34 | -50.65 |
| Gurugram | Day | 577.50 | 11.88 | 15.00 | 139.44 | 34.81 | 7.00 | 0.00 | 97.63 |
| Hyderabad | Night | 478.21 | 11.08 | 11.89 | 114.65 | 58.00 | 7.00 | 101.80 | -52.14 |
| Hyderabad | Day | 575.15 | 11.80 | 15.00 | 138.94 | 34.80 | 7.00 | 0.00 | 97.14 |

Revenue follows the supplied cost sheet. Take 22% of GMV after discount, add delivery fee, then deduct hourly rider cost and ₹7 packaging. For nights, divide ₹2,300 across deliveries from that store on that date. The grid has 16 × 56 = 896 shifts, all active. Charges reconcile to ₹20,60,800. The app spreads any idle shift cost across the same store’s active deliveries for the period.

Refunds reduce net GMV. If they also reduce the merchandise revenue base, night CM falls to −₹24.36 and day CM to ₹94.88. The decision holds.

## Did the offer change purchasing?

The 42,000 assignments include every nonbuyer. Control recorded 13,589 night orders among 20,902 people. Free recorded 15,754 among 21,098. The split is 50.23% free, about 0.96 standard deviations from half. Every delivered night fee agreed with assignment.

| Home city | Control | Free |
| --- | --- | --- |
| Mumbai | 6254 | 6387 |
| Bengaluru | 7119 | 7255 |
| Hyderabad | 3731 | 3727 |
| Gurugram | 3798 | 3729 |

Signup age was about three days lower in the free arm, with a confidence interval excluding zero. Pre-launch order frequency was similar. The adjusted estimates below give a similar result. Balance on observed attributes cannot exclude interference through shared delivery capacity.

| Outcome | Paid | Free | Gap | 95% interval | p |
| --- | --- | --- | --- | --- | --- |
| Prior orders | 3.4141 | 3.4076 | -0.0066 | -0.0648 to 0.0517 | 0.826 |
| Signup age (days) | 256.5688 | 253.6172 | -2.9516 | -5.1614 to -0.7419 | 0.009 |
| Conversion (%) | 21.1750 | 21.5281 | 0.3531 | -0.4307 to 1.1369 | 0.377 |
| Orders per user | 0.6501 | 0.7467 | 0.0966 | 0.0670 to 0.1262 | <0.001 |
| AOV | 474.5427 | 475.5359 | 0.9932 | -4.2066 to 6.1930 | 0.708 |
| CM per order | -8.3149 | -32.9137 | -24.5987 | -26.1694 to -23.0281 | <0.001 |
| CM per user | -5.4058 | -24.5768 | -19.1711 | -20.4999 to -17.8422 | <0.001 |
| Variable CM per user | 40.2984 | 27.8210 | -12.4774 | -14.1554 to -10.7994 | <0.001 |
| Day orders per user | 3.4213 | 3.4539 | 0.0326 | -0.0260 to 0.0912 | 0.275 |
| Late − early weekly | 0.0013 | -0.0106 | -0.0119 | -0.0159 to -0.0079 | <0.001 |

Free minus control. Conversion means at least one night delivery. Its difference is in percentage points. Two-sided normal tests use independent user-level variances and pointwise 95% intervals. For AOV and CM per order, divide arm totals and estimate uncertainty from each user’s numerator less the ratio times order count, scaled by mean orders. Buyer composition can change. Allocated staffing is shared, so use variable CM per assigned user for the fee decision.

### Does the result survive adjustment?

After adjustment, free delivery added about 97 night orders per 1,000 assigned customers over eight weeks. Contribution before staffing fell by ₹12.48 per customer (95% interval from ₹10.84 to ₹14.03 lost). The interval for conversion includes zero. The fall in weekly lift persists after adjustment.

| Free minus paid | Original | Adjusted | Adjusted 95% bootstrap interval |
| --- | ---: | ---: | ---: |
| Night conversion (pp) | 0.3531 | 0.3558 | -0.4118 to 1.1380 |
| Night orders per user | 0.0966 | 0.0968 | 0.0686 to 0.1270 |
| Variable CM per user (INR) | -12.48 | -12.48 | -14.03 to -10.84 |
| Day orders per user | 0.0326 | 0.0364 | -0.0086 to 0.0813 |
| Weekly change in night orders/user | -0.0119 | -0.0119 | -0.0161 to -0.0080 |
| Basket value (INR) | 0.99 | 0.93 | -4.04 to 5.79 |
| CM per order (INR) | -24.60 | -24.92 | -26.49 to -23.37 |

We fit separate linear regressions in each arm with signup age, pre-launch orders and home city indicators, then average predictions over the pooled customer mix. Conversion is in percentage points. AOV and contribution per order divide standardized amounts by standardized orders. Weekly change compares weeks 5–8 with weeks 1–4.

We resample whole customers within each arm 2,000 times with replacement, keeping zero-order users and eight-week histories together. Each draw refits both models and recomputes the pooled mix. The 2.5th and 97.5th percentiles give pointwise intervals. The randomized differences remain primary. Neither approach eliminates shared-capacity spillovers or changes in buyer composition.

Run [experiment.py](experiment.py) with Python to verify [both sets of intervals](fee_effects.csv). The random seed is 20260928.

### Weekly frequency per 1,000 assigned customers

| Week | Paid | Free | Lift in orders | 95% interval |
| --- | --- | --- | --- | --- |
| 1 | 79.37 | 108.40 | 29.03 | 22.24 to 35.82 |
| 2 | 78.89 | 100.34 | 21.45 | 14.91 to 27.99 |
| 3 | 85.11 | 95.36 | 10.25 | 3.65 to 16.85 |
| 4 | 79.04 | 90.44 | 11.40 | 5.11 to 17.69 |
| 5 | 80.14 | 88.30 | 8.17 | 1.85 to 14.48 |
| 6 | 81.48 | 91.67 | 10.19 | 3.81 to 16.57 |
| 7 | 81.86 | 87.97 | 6.11 | -0.31 to 12.53 |
| 8 | 84.25 | 84.23 | -0.02 | -6.32 to 6.27 |

The weekly gap shrank by 11.92 orders per 1,000 users between the first and last four weeks. The comparison uses each person’s change in weekly average. This supports fading lift. It cannot identify why the effect faded or establish a permanent zero effect.

## Daytime activity and demand outlook

Night buyers averaged 3.454 daytime orders before launch and 3.439 afterward. Other users went from 3.399 to 3.437. These groups self-select. The randomized estimate of 0.033 extra daytime orders per assigned user also includes zero in its interval.

Weekly night volume was 3,946, 3,766, 3,791, 3,560, 3,538, 3,637, 3,567 and 3,538. Predicting weeks 5–8 successively from earlier weeks gave mean absolute errors of 55, 77.5 and 89.1 for trailing windows of one, two and four weeks. The shortest window won.

**Base forecast**  3,538 orders in each week starting 23 Nov, 30 Nov, 7 Dec and 14 Dec 2026. Total 14,152. Four one-step tests cannot validate a four-week horizon. Reforecast if fees or coverage change.

## How many night deliveries should stores plan for?

From 23 November through 20 December 2026, the forecast is **14,152 deliveries**, with an approximate 80% prediction interval of **13,170–15,134** under unchanged coverage and pricing.

| Market | Per week | Four weeks | Four-week 80% interval |
| --- | ---: | ---: | ---: |
| Bengaluru | 1,223 | 4,892 | 4,417 to 5,367 |
| Mumbai | 1,111 | 4,444 | 4,110 to 4,778 |
| Gurugram | 619 | 2,476 | 2,342 to 2,610 |
| Hyderabad | 585 | 2,340 | 2,141 to 2,539 |
| Network | 3,538 | 14,152 | 13,170 to 15,134 |

Repeating the latest week had the smallest mean absolute error across ten overlapping weekly predictions. At the end of weeks 4–7, each model used only data available then to predict every remaining week through week 8. The one complete four-week test predicted 14,240 deliveries against 14,280 observed. These weeks also informed model selection.

| Method | Network MAE in orders |
| --- | ---: |
| Last week | 45.4 |
| Two-week mean | 67.3 |
| Exponential smoothing | 83.92 |
| Four-week mean | 122.78 |
| All-history weekday mean | 165.77 |

Run [forecast.py](forecast.py) with Python to reproduce the comparison. The [dashboard](https://zippto-by-narendra.streamlit.app/) includes all 28 dates, individual city results and the backtest CSV.

Each method combines matching weekdays. Exponential smoothing gives the newest observation weight 0.5. Models compete on network weekly totals. Daily patterns are planning assumptions. The chosen method repeats the last seven dates by weekday in each city.

For a horizon of H weeks and historical weights w, the approximate 80% prediction half-width is t(0.90, df) × s × √(H + H² Σw²). The residual standard deviation s comes from projecting eight weekly totals onto a constant and w, leaving six degrees of freedom for the selected model. This accounts for uncertainty in the estimated level. It assumes independent, stable, approximately normal weekly demand and ignores selection uncertainty. Compute network intervals from network totals because cities may move together.

## Audit trail  |  3 August to 22 November 2026

| Check | Before | Affected | After | Action |
| --- | --- | --- | --- | --- |
| UTC | 340,249 | 102,224 | 340,249 | Add 330 minutes only to Z timestamps |
| Service city | 340,249 | 102,359 | 340,249 | Map store ID to canonical city |
| Home city | 340,249 | 917 | 340,249 | Keep separate for balance |
| Duplicate IDs | 340,249 | 3,702 | 336,547 | Keep one normalized event |
| Test flags | 336,547 | 900 | 335,647 | Exclude |
| Cancellations | 335,647 | 8,661 | 326,986 | Exclude |
| Refund events | 326,986 | 10,005 | 316,981 | Attach amounts to parent |
| Launch window | 316,981 | 143,255 | 173,726 | Keep from 28 Sep IST |

The first three checks overlap. After normalizing local time and service city and ignoring source labels, zero duplicate IDs conflicted. Delivered store and rider cities agreed. Remove the trailing -R to attach negative events to the original sale. Zero unmatched refunds. Leave unused promo codes blank. Use placement time from 00:00 inclusive to 04:00 exclusive. Delivery at the promised minute counts as on time.

### AI judgment

AI assisted with the analysis code, statistical checks, SQL, dashboard and writing. An early AI check inferred ₹25 for every control purchase and ₹0 for every free purchase across both shifts. That was wrong for daytime. Summing recorded fees gave ₹21,65,745 across 144,383 day deliveries, exactly ₹15 each on average. The analysis uses recorded fees, and the ₹25 scenario is restricted to nights. A separate pass over the source rows checked duplicate agreement, parent links and night fees. The app compares all 12 SQL outputs with those independent calculations on startup.

## Answer table  |  MySQL 8

Use mysql/schema.sql to create the tables. Import the four CSVs, then run mysql/prepare.sql and answers.sql in one MySQL Workbench session. The dashboard executes the same 12 queries locally against equivalent tables.

| # | Question | Answer | SQL |
| --- | --- | --- | --- |
| 1 | Delivered · all weeks | 316,981 | `SELECT COUNT(*) AS delivered FROM z_delivered` |
| 2 | Net GMV · ranked | Bengaluru ₹32123771.74 · Mumbai ₹29164027.49 · Gurugram ₹17017372.66 · Hyderabad ₹16815852.52 | `SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv_inr, RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank FROM z_post GROUP BY city ORDER BY city_rank` |
| 3 | Night share | 16.89039% | `SELECT ROUND(100.000000 * SUM(CASE WHEN band='Night' THEN 1 ELSE 0 END) / COUNT(*),8) AS night_pct FROM z_post` |
| 4 | AOV | Night ₹475.076 · day ₹575.301 | `SELECT band, ROUND(AVG(CAST(gmv AS DECIMAL(18,8))),8) AS aov FROM z_post GROUP BY band ORDER BY band` |
| 5 | On time | Night 80.3122% · day 66.5840% | `SELECT band, ROUND(100.000000 * SUM(on_time)/COUNT(*),8) AS on_time_pct FROM z_post GROUP BY band ORDER BY band` |
| 6 | Contribution / order | Night −₹21.52177 · day ₹97.17428 | `SELECT band, ROUND((SUM(variable_cm) - CASE WHEN band='Night' THEN (SELECT SUM(fixed_cost) FROM z_fixed) ELSE 0 END) / COUNT(*),8) AS cm_per_order FROM z_post GROUP BY band ORDER BY band` |
| 7 | Lowest night CM | Hyderabad −₹52.14 | `SELECT p.city, ROUND((SUM(p.variable_cm)-f.fixed_cost)/COUNT(*),8) AS cm_per_order FROM z_post AS p JOIN z_fixed AS f ON p.city=f.city WHERE p.band='Night' GROUP BY p.city,f.fixed_cost ORDER BY cm_per_order ASC LIMIT 1` |
| 8 | Night repeat | 7,687 / 8,968 = 85.7159% | `SELECT ROUND(100.000000 * SUM(CASE WHEN n>=2 THEN 1 ELSE 0 END) / COUNT(*),8) AS repeat_pct FROM z_users WHERE n>0` |
| 9 | Refund / GMV | Night 2.7188% · Day 1.8104% | `SELECT band, ROUND(100.000000 * SUM(refund)/NULLIF(SUM(gmv),0),8) AS refund_pct FROM z_post GROUP BY band ORDER BY band` |
| 10 | Duplicate rows | 3,702 | `SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates FROM orders` |
| 11 | UTC rows | 102,224 | `SELECT COUNT(*) AS utc_rows FROM orders WHERE RIGHT(TRIM(created_at),1)='Z'` |
| 12 | Orders per assigned user | Free 0.74671 · control 0.65013 · lift 14.855% | `WITH rates AS ( SELECT AVG(CASE WHEN experiment_group='free_delivery' THEN CAST(n AS DECIMAL(18,10)) END) AS free_rate, AVG(CASE WHEN experiment_group='control' THEN CAST(n AS DECIMAL(18,10)) END) AS paid_rate FROM z_users ) SELECT ROUND(free_rate,8) AS free_orders_per_user, ROUND(paid_rate,8) AS control_orders_per_user, ROUND(100*(free_rate/NULLIF(paid_rate,0)-1),8) AS lift_pct FROM rates` |

## Who kept ordering after midnight?

**Cohort retention** follows buyers from their first night order. Of the 8,793 buyers we could observe the following week, 2,870 returned that week (**32.64%**). The broader 85.72% repeat rate includes second orders in the same week or any later week.

**Customer segments** groups all 42,000 assigned users by night activity. Just 2,278 ordered in four or more weeks, yet they placed **41.30% of night orders**. Later arrivals had less time to qualify.

**Store rankings** compares contribution after 56 nights of staffing, including empty nights. Only **SBEN01** in Bengaluru finished above zero, earning ₹636.62. It averaged 46.21 orders per night against 45.99 needed to break even at the observed order mix. Closing a store may leave some costs in place.

Each view in the [live dashboard](https://zippto-by-narendra.streamlit.app/) includes a summary CSV download. To reproduce these results, run [mysql/insights.sql](mysql/insights.sql) in the same MySQL 8 session after [mysql/prepare.sql](mysql/prepare.sql).


## Numerical checks and AI judgment

All checks use delivered orders across the full 16 weeks. Missing values fail. A sale without a linked refund receives zero refunded.

| Rule | Orders checked | Flagged |
| --- | ---: | ---: |
| Order value above zero | 316,981 | 0 |
| Discount between zero and order value | 316,981 | 0 |
| Refund between zero and order value | 316,981 | 0 |
| Delivery fee at least zero | 316,981 | 0 |
| Promised minutes above zero | 316,981 | 0 |
| Actual delivery minutes above zero | 316,981 | 0 |

The initial Ask Owl rule treated the smallest number as the worst outcome. A higher refund rate is worse, while a lower contribution is worse. The revised logic is tested with four ranking questions for each of ten measures. [See the test cases](test_owl.py).

AI supported drafting and implementation. The [independent audit](https://github.com/Narendra-Jogi/Zippto-Night-Owl-Analytics/actions/runs/51909549028) reproduced the 12 results from source files. Statistical checks cannot predict what people will pay at untested prices. The CFO Decision Lab labels those assumptions as scenarios.
