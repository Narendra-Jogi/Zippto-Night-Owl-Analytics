![Zippto Night Owl · The city sleeps. The data speaks. Across four cities, 16 stores delivered 29,343 orders in 56 nights.](assets/after-midnight.svg)

**[Open interactive dashboard](https://zippto-by-narendra.streamlit.app/)** · [CFO report (PDF)](Report.pdf) · [Read online](Report.md) · [12 MySQL queries](answers.sql) · [Streamlit source](app.py) · [Test runs](https://github.com/Narendra-Jogi/Zippto-Night-Owl-Analytics/actions)

# Who orders groceries at midnight?

At midnight on 28 September 2026, Zippto kept 16 stores open for four extra hours. Customers in Bengaluru, Mumbai, Gurugram and Hyderabad could now order groceries until 4 AM.

By the end of the first week, riders had delivered **3,946 late-night orders**. That answered the first question. People were awake, and they were ordering.

**Would they come back?**

Over the next seven weeks, the total reached 29,343 deliveries. Of the 8,968 people who tried the night service during those eight weeks, **7,687 ordered at least twice**.

There was a catch. Some customers paid ₹25 for delivery. Others paid nothing.

## Would they come back without free delivery?

Zippto had randomly assigned 42,000 customers to two groups. About half got free night delivery. The rest paid the usual fee. That split gave us a way to see how much the offer changed ordering behaviour.

In week one, the free group placed **29 extra orders per 1,000 assigned customers**. By week eight, the groups were ordering at almost the same rate.

The **85.72% repeat rate** tells us what share of night buyers returned. It leaves out everyone who never tried the service. To measure the effect of the waiver, we counted all 42,000 customers, including those who placed zero orders.

Across the eight weeks, free delivery increased orders per assigned customer by **14.85%**. But the extra orders didn’t replace the fees Zippto gave up. Before staffing costs, the waiver reduced contribution by **₹12.48 per assigned customer**.

<details>
<summary><strong>Inspect the experiment and confidence intervals</strong></summary>

| Eight-week outcome | Paid ₹25 | Free | Free minus paid · 95% CI |
| --- | ---: | ---: | ---: |
| Assigned customers | 20,902 | 21,098 | — |
| Night deliveries | 13,589 | 15,754 | — |
| Night orders per customer | 0.6501 | 0.7467 | +0.0670 to +0.1262 |
| Ordered at least once at night | 21.18% | 21.53% | −0.43 to +1.14 pp |
| Average basket | ₹474.54 | ₹475.54 | −₹4.21 to +₹6.19 |
| Contribution per customer before staffing | ₹40.30 | ₹27.82 | −₹14.16 to −₹10.80 |

The chart shows the free group’s weekly orders per 1,000 assigned users minus the paid group’s rate. The gap fell by 11.92 orders per 1,000 between the first and last four weeks, with a 95% interval of 7.92 to 15.93 fewer orders. The final week alone cannot establish that the effect disappeared permanently.

The analysis uses customer-level uncertainty estimates. Signup age differed by about three days between groups. Shared delivery capacity could also affect both groups. These are reasons to check the result in a follow-up trial.

</details>

**Does signup age explain the result?** After adjustment, free delivery added about 97 night orders per 1,000 assigned customers over eight weeks. Contribution before staffing fell by ₹12.48 per customer (95% interval from ₹10.84 to ₹14.03 lost). Explore all seven outcomes in **Fee experiment**. [See the resampling results](fee_effects.csv) or run `python experiment.py` from the project root to verify them. The [script](experiment.py) refits separate models in 2,000 customer samples and checks the adjusted estimates against a second regression formulation. Use `python experiment.py --write` to regenerate the aggregate CSV after a data update.

## What did it cost to keep the lights on?

![Night contribution was negative ₹6.32 lakh across both groups. Weekly order lift from the waiver fell from 29 per 1,000 customers to roughly zero.](assets/night-shift.svg)

Across both groups, night deliveries generated **₹14.29 lakh** after rider and packaging costs. Staffing the stores cost **₹20.61 lakh**, leaving a **₹6.32 lakh loss** over eight weeks. That’s the result for the whole night service, including paid orders.

Each open store costs **₹2,300 a night**, whether it delivers one order or fifty. After the rider and packaging costs, the average night order left ₹48.71 to cover that bill. At the observed mix, a store needed about **48 deliveries** to break even. It averaged **32.75**.

What if Zippto charged everyone ₹25 and kept 90% of orders?

| Market | Volume needed to break even | Eight-week contribution at 90% | Next move |
| --- | ---: | ---: | --- |
| Bengaluru | 81.7% | +₹52,573 | Pilot paid nights |
| Mumbai | 93.1% | −₹17,114 | Test store SMUM02 separately |
| Gurugram | 160.4% | −₹2,26,147 | Rework shift costs |
| Hyderabad | 162.2% | −₹2,29,289 | Pause expansion |

The scenario assumes the same basket mix, rider rates and staffing. Values above 100% mean the city needs **more orders than it currently receives**. Even with zero lost orders, charging ₹25 everywhere would still leave a ₹2.38 lakh shortfall.

<details>
<summary><strong>Open the dashboard preview and cost calculation</strong></summary>

![Static overview of 29,343 night deliveries, the contribution calculation and losses by city](assets/night-overview.svg)

[Explore these results in Streamlit](https://zippto-by-narendra.streamlit.app/). Select **Night** and **Bengaluru** to see 10,070 deliveries, then drill down to a store and hour.

| Per delivery | Day | Night |
| --- | ---: | ---: |
| Gross basket | ₹575.30 | ₹475.08 |
| Delivered on time | 66.58% | 80.31% |
| Refunded share of GMV | 1.81% | 2.72% |
| Contribution after costs | +₹97.17 | −₹21.52 |

The cost sheet gives Zippto 22% of the basket after discounts plus the delivery fee. A night delivery generated ₹113.71 of revenue. Subtract ₹58 for the rider, ₹7 for packaging and ₹70.23 for the store to reach **−₹21.52**.

The full schedule includes 16 stores × 56 nights. All 896 shifts had orders. Staffing cost ₹20,60,800 in total. Charging each store’s cost to its own deliveries explains why low-volume cities face larger losses.

</details>

## Where should Zippto keep the lights on?

**End the blanket waiver and pilot paid nights in Bengaluru.** At ₹25 per delivery, Bengaluru could afford to lose about 18% of current volume. In Hyderabad, the same fee would still require about 62% more orders.

The fee experiment answered a pricing question. To find out whether staying open actually creates new business, Zippto needs a different test.

Randomly assign comparable store catchments to **paid night delivery** or **midnight closure** for eight weeks. Measure all-day contribution per eligible customer so an order that simply shifts to breakfast still counts. Track delays and cancellations alongside the financial result.

<details>
<summary><strong>Trace the data from 340,249 raw events to 316,981 deliveries</strong></summary>

| Cleaning step | Rows removed from order count | Rows remaining |
| --- | ---: | ---: |
| Raw events across 16 weeks | — | 340,249 |
| Deduplicate normalized order IDs | 3,702 | 336,547 |
| Exclude test orders | 900 | 335,647 |
| Exclude cancellations | 8,661 | 326,986 |
| Attach refunds to original orders | 10,005 | **316,981** |

Before deduplication, 102,224 UTC timestamps were converted to IST and 102,359 city labels were standardized using store IDs. Refunds reduce net GMV and stay linked to the original delivery.

**Launch window** · 28 September through 22 November 2026. Of 173,726 deliveries, 29,343 were placed from midnight up to, but excluding, 04:00 IST.

</details>

## Who kept ordering after midnight?

**Cohort retention** follows buyers from their first night order. Of the 8,793 buyers we could observe the following week, 2,870 returned that week (**32.64%**). The broader 85.72% repeat rate includes second orders in the same week or any later week.

**Customer segments** groups all 42,000 assigned users by night activity. Just 2,278 ordered in four or more weeks, yet they placed **41.30% of night orders**. Later arrivals had less time to qualify.

**Store rankings** compares contribution after 56 nights of staffing, including empty nights. Only **SBEN01** in Bengaluru finished above zero, earning ₹636.62. It averaged 46.21 orders per night against 45.99 needed to break even at the observed order mix. Closing a store may leave some costs in place.

Each view in the [live dashboard](https://zippto-by-narendra.streamlit.app/) includes a summary CSV download. To reproduce these results, run [mysql/insights.sql](mysql/insights.sql) in the same MySQL 8 session after [mysql/prepare.sql](mysql/prepare.sql).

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

## CFO Decision Lab

Open **CFO Decision Lab** in the [live dashboard](https://zippto-by-narendra.streamlit.app/) to compare eight weeks of actual contribution with a hypothetical strategy. Current operations reproduce the recorded fee mix. Growth first assumes a ₹10 fee and 110% of actual volume. Profitability first assumes ₹30, 90% volume, ₹50 rider cost and ₹2,000 staffing per night. These are illustrative inputs. The experiment tested ₹0 against ₹25.

Use **Custom** for price, rider, packaging, staffing and volume changes. Select operating cities and close individual stores. Closed stores lose all volume and retain their original staffing costs unless you change the avoidable share. No demand transfers to another store or daytime. Open stores keep their original basket mix.

[Scenario calculations](decision_lab.py) · [Reconciliation tests](test_lab.py) · Download the store-level CSV in the dashboard to review assumptions and changes.

## Ask Owl about the numbers

Open **Ask Owl** in the [dashboard](https://zippto-by-narendra.streamlit.app/). Start with **Which city has the lowest margin?** Then try **Why?**, **What about Bengaluru?** and **By week**. Expand the calculation to see the source totals or download the answer as CSV.

| Question | What to look for |
| --- | --- |
| Compare night margin in Hyderabad and Bengaluru | Revenue, rider, packaging and allocated staffing per order |
| Which store has the highest total contribution? | A ranking by rupees across all selected deliveries |
| Repeat by week | Distinct buyers and repeat buyers within each week |
| Did free delivery build a habit? | The full randomized experiment, including people who placed no orders |

The [question parser](owl.py) maps supported phrases to fixed calculations on cleaned data. It uses no external language model or API key. Ask one metric at a time. Explicit filters in a question override the dashboard selection for that answer. Follow-ups inherit context until you clear the chat or change the dashboard filters. Session history retains the latest 20 turns. Cost comparisons describe where margins differ. They cannot prove causation.

Run `python test_owl.py` to check answers and unsupported requests against the original dataset.

## Check the results

[Read the plain-language walkthrough](Zippto-Explained.md) for a worked order, fee experiment, forecast and AI corrections. The **Data quality** page shows six numerical checks covering every delivered order. Run `python test_owl.py` to verify the 40 city ranking questions and `python test_recovery.py` to test the backup.

The dashboard retries a failed source download once, then rechecks a previously validated copy stored outside the repository. A host reset can clear this copy. Without valid data the summary and PDF stay available while filters are paused. The [public browser check](https://github.com/Narendra-Jogi/Zippto-Night-Owl-Analytics/actions/workflows/public-dashboard.yml) runs daily and on relevant updates.

## Run the 12 queries in MySQL Workbench

1. Extract the [original v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). Run [mysql/schema.sql](mysql/schema.sql) once on a MySQL 8 server. It creates a fresh database named `zippto_practice_v11`.
2. Use the Table Data Import Wizard to import `orders.csv`, `stores.csv`, `cost_rider_by_hour.csv` and `experiment_assignment.csv` into their matching existing tables. Keep timestamps as text. The cost sheet supplies the 22% margin, ₹7 packaging charge and ₹2,300 nightly shift cost.
3. Run [mysql/prepare.sql](mysql/prepare.sql) and check the intermediate counts. Keep this connection open. If you reconnect, run the preparation script again to recreate the temporary tables.
4. Run [answers.sql](answers.sql) in the same session. Compare the 12 result sets with the [answer table](Report.md). The report rounds figures for display.

[Automated verification](verify_mysql.py) loads the CSVs into a disposable MySQL 8 database. It compares all 12 results with the dashboard and the independently calculated reference values. No customer-level records are committed.

<details>
<summary><strong>Run the Streamlit app locally</strong></summary>

From the project root with Python 3.12, run the following commands.

```sh
python -m pip install -r requirements.txt
python smoke_test.py
python -m streamlit run app.py
```

The [analysis engine](engine.py) reads the organizer’s ZIP directly or uses a local copy named `zippto_night_owl_v1.1.zip`. Streamlit runs the shared MySQL-compatible SELECT statements locally with DuckDB over equivalent pandas tables. It checks all 12 results before rendering and needs no MySQL server or credentials. Use **Overview** to explore a city and store, **Unit economics** to test a price change, and **Data quality** to inspect each query. **Ask Owl** supports conversational follow-ups and charts for supported metrics.

</details>

---

**[Narendra Jogi](https://github.com/Narendra-Jogi)** · India AI Open · Data Analyst (Gen AI)  
MySQL 8 · Python · pandas · Plotly · Streamlit
