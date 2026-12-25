<div align="center">

# 🦉 Zippto Night Owl

## Does midnight delivery pay?

### 🌙 *The city sleeps. The data speaks.*

![SQL with DuckDB](https://img.shields.io/badge/SQL-DuckDB-8B5CF6?style=for-the-badge)
![Python and pandas](https://img.shields.io/badge/Python-pandas-7050AB?style=for-the-badge)
![Dashboard in Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-A855F7?style=for-the-badge)
![Plotly charts](https://img.shields.io/badge/Charts-Plotly-6554C0?style=for-the-badge)
![42,000 assigned users](https://img.shields.io/badge/Assigned_users-42%2C000-247568?style=for-the-badge)

**[Dashboard preview](#dashboard-preview) · [City results](#city-results) · [Fee experiment](#fee-experiment) · [Data quality](#data-quality)**

</div>

---

## 🌃 Welcome to the night shift

At midnight, 16 Zippto stores across four cities kept their doors open. For eight weeks, half the customers in a randomized trial could order without paying the usual ₹25 night delivery fee.

The Growth team wanted to know whether customers would come back. The CFO wanted to know whether those orders paid for the extra shift.

**85.72% of night buyers ordered again, yet Zippto lost ₹6.32 lakh on night deliveries.** The key was how many orders each store could serve before 4 AM.

> **Recommendation** · End the blanket waiver. Test paid nights in Bengaluru before expanding to more stores.

<a id="dashboard-preview"></a>

## 📊 Dashboard preview

![Night delivery overview showing 29,343 orders, a ₹21.52 loss per order and losses across four cities](assets/night-overview.svg)

*Static preview using the eight weeks since launch. The interactive Streamlit app is pending deployment.*

### Where the money went

| Per delivered order | Day | Night |
| --- | ---: | ---: |
| Average basket | ₹575.30 | ₹475.08 |
| On-time delivery | 66.58% | 80.31% |
| Refunded share of GMV | 1.81% | 2.72% |
| **Contribution after costs** | **+₹97.17** | **−₹21.52** |

Each night order brought in **₹113.71** of revenue under the supplied cost rules. After ₹58 for the rider and ₹7 for packaging, ₹48.71 remained to cover staffing. Keeping a store open cost ₹2,300 per night, or **₹70.23 per order** at the observed volume.

The average store handled **32.75 orders per night**. At the same basket mix and fees, it would need about **48 orders** to cover a shift.

<a id="city-results"></a>

## 📍 Which cities could break even?

If every delivery carried a ₹25 fee, how much of today's volume would each city need to keep?

| City | Night orders | Contribution per order | Volume needed at ₹25 |
| --- | ---: | ---: | ---: |
| Bengaluru | 10,070 | −₹1.77 | 81.7% |
| Mumbai | 8,973 | −₹9.41 | 93.1% |
| Gurugram | 5,239 | −₹50.65 | 160.4% |
| Hyderabad | 5,061 | −₹52.14 | 162.2% |

Bengaluru could lose about 18% of its night orders and still break even. Hyderabad would need **62% more orders**. Restoring the fee alone would leave a network-wide loss of **₹2.38 lakh** even if every order stayed.

*This scenario holds staffing, basket mix and rider rates constant. Actual demand after a price change remains uncertain.*

<a id="fee-experiment"></a>

## 🧪 Did free delivery build a habit?

The experiment included **all 42,000 assigned customers**, including those who never ordered. This keeps the original randomized comparison intact.

| Eight-week outcome | Paid delivery | Free delivery |
| --- | ---: | ---: |
| Assigned customers | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned customer | 0.6501 | 0.7467 |
| Customers who ordered at night | 21.18% | 21.53% |
| Contribution per customer before staffing | ₹40.30 | ₹27.82 |

- **Frequency rose 14.85%.** The free group placed 0.0966 more night orders per assigned customer, with a 95% confidence interval of 0.0670 to 0.1262.
- **The waiver cost ₹12.48 per assigned customer** before staffing. The 95% confidence interval for the loss was ₹10.80 to ₹14.16.
- **The early advantage faded.** In week one, free delivery generated about 29 extra night orders per 1,000 assigned customers. By week eight, the gap was near zero.

The high repeat rate describes the 8,968 customers who bought at night. It cannot tell us whether the waiver created a lasting habit. The experiment also leaves open what customers would do if stores closed at midnight.

<a id="data-quality"></a>

## 🔎 From raw events to delivered orders

| Cleaning step | Rows removed from order count | Rows remaining |
| --- | ---: | ---: |
| Raw events across 16 weeks | — | 340,249 |
| Deduplicate normalized order IDs | 3,702 | 336,547 |
| Exclude test orders | 900 | 335,647 |
| Exclude cancellations | 8,661 | 326,986 |
| Attach refunds to original orders | 10,005 | **316,981** |

Before deduplication, 102,224 UTC timestamps were converted to IST and 102,359 city labels were standardized using store IDs. Refunds reduce net GMV and stay linked to the original delivery.

**Launch window** · 28 September through 22 November 2026. Of 173,726 deliveries, 29,343 were placed from midnight up to, but excluding, 04:00 IST.

<details>
<summary><strong>How the margin calculation works</strong></summary>

- Net GMV equals gross merchandise value less refunds.
- Revenue follows the organizer’s cost sheet and equals 22% of the basket after discounts plus the delivery fee.
- Contribution deducts hourly rider costs, packaging and each order’s share of the overnight store charge.
- The full grid contains 16 stores × 56 nights, or 896 shifts. Every shift incurred ₹2,300, and all 896 had deliveries.

</details>

---

<div align="center">

**Narendra Jogi** · India AI Open · Data Analyst (Gen AI) · Build

[GitHub profile](https://github.com/Narendra-Jogi)

</div>
