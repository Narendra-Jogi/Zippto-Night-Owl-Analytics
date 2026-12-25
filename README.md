![Zippto Night Owl — The city sleeps. The data speaks. Night operations lost ₹6.32 lakh. Free delivery’s weekly lift fell from 29 extra orders per 1,000 assigned users to roughly zero.](assets/night-shift.svg)

**Decision memo**　／　28 Sep – 22 Nov 2026　／　4 cities　／　16 stores

# Should Zippto keep delivering after midnight?

**Keep a paid pilot in Bengaluru and stop waiving the fee across all four cities.** Bengaluru can cover its night shift at ₹25 per delivery if it keeps about 82% of current orders. In Hyderabad, even keeping every order would leave a large gap.

There are two decisions here. The customer experiment tells us what free delivery changed. The store accounts tell us what it costs to stay open.

## What ₹25 bought

In the first week, customers offered free delivery placed **29 extra night orders per 1,000 people** compared with the paid group. By week eight, the two groups were ordering at almost the same rate.

Across all eight weeks, the waiver raised orders per assigned customer by **14.85%**. It also reduced contribution before staffing by **₹12.48 per assigned customer**. The extra orders didn't replace the fees Zippto gave up.

> **Did a habit form?** Of the 8,968 night buyers, 7,687 came back for another night order. That 85.72% repeat rate tells us what buyers did. To measure what the waiver changed, we need all 42,000 people randomly assigned, including those who never ordered.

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

## The ₹2,300 question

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

*Static preview · Interactive Streamlit deployment pending.*

| Per delivery | Day | Night |
| --- | ---: | ---: |
| Gross basket | ₹575.30 | ₹475.08 |
| Delivered on time | 66.58% | 80.31% |
| Refunded share of GMV | 1.81% | 2.72% |
| Contribution after costs | +₹97.17 | −₹21.52 |

The cost sheet gives Zippto 22% of the basket after discounts plus the delivery fee. A night delivery generated ₹113.71 of revenue. Subtract ₹58 for the rider, ₹7 for packaging and ₹70.23 for the store to reach **−₹21.52**.

The full schedule includes 16 stores × 56 nights. All 896 shifts had orders. Staffing cost ₹20,60,800 in total. Charging each store’s cost to its own deliveries explains why low-volume cities face larger losses.

</details>

## What to test next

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

---

**[Narendra Jogi](https://github.com/Narendra-Jogi)** · India AI Open · Data Analyst (Gen AI)  
Python · pandas · DuckDB SQL · Plotly · Streamlit
