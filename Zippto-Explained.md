# Zippto Night Owl · Walkthrough

## Start with the decision

Zippto delivered 29,343 night orders in eight weeks. Each order left ₹48.71 before staffing. Staffing cost ₹70.23 per order, so the average loss was ₹21.52. Test paid nights in Bengaluru first. Keep tracking total daily contribution because customers might switch to daytime.

## Explain the work with one example at a time

**Why convert timestamps first?** An order at 20:00 UTC on 27 September becomes 01:30 IST on 28 September. That changes its date, its shift and whether it belongs in the launch period. Only timestamps ending in Z need conversion. Exactly 04:00 belongs to the day shift.

**How did 340,249 rows become 316,981 orders?** Remove 3,702 duplicates, 900 test events and 8,661 cancellations. Link 10,005 refund rows to their original sales. A ₹100 refund on a ₹500 order leaves one order and ₹400 net GMV.

**Did you check the numbers?** Six rules check every delivered order. For example, a ₹600 discount on a ₹500 basket would fail. The original data passed. A test with deliberately invalid values confirmed that the checks catch errors.

**How does margin work?** Multiply the basket after discounts by 22%, add the recorded delivery fee and deduct rider, packaging and staffing. A ₹500 basket with ₹50 off and a ₹25 fee gives ₹124 revenue. Subtract ₹58 for the rider and ₹7 for packaging to leave ₹59. A store with 50 deliveries shares ₹2,300 across them, or ₹46 each, leaving ₹13. This example illustrates one store-night. All 896 scheduled shifts count even if empty.

**Why count people who never ordered?** The offer was assigned to people. A customer who ordered zero times is part of the experiment. Counting only buyers would hide whether the offer attracted customers.

**Did the waiver work?** Free users averaged 0.7467 night orders and paid users 0.6501. Divide the first by the second and subtract one to get 14.85% lift. Contribution before staffing fell ₹12.48 per assigned user. Staffing was shared, so this measure isolates the fee decision while stores stay open.

**Could the result be wrong?** Customers in the free group had signed up about three days more recently. Comparing people with a similar mix of signup age, home city and previous orders gave nearly the same result. Shared riders could still link the groups. The conversion interval runs from −0.43 to +1.14 percentage points. It includes zero, so conversion could have moved either way.

**What is bootstrapping?** Draw customers with replacement within each group 2,000 times. Keep all orders for each sampled customer together. Recalculate the effect each time and use the middle 95% of results as an uncertainty range.

**Why are repeat and retention different?** Two deliveries on the same night count as repeat. Next-week retention requires an order in the following week. Only people with a full follow-up week enter that comparison.

**Why forecast 14,152?** Repeating the latest week had the smallest average error among five methods. Multiply 3,538 by four. Only one historical test covered four weeks, so treat this as a short-term plan.

**How does Ask Owl work?** It matches supported phrases to calculations. For example, the worst refund rate is the highest refunded share of GMV. The worst margin is the lowest contribution. Check the scope and expand the calculation. Unsupported requests may need rephrasing.

**What did AI get wrong?** An early suggestion used the night fee rule for daytime. Actual daytime fees averaged ₹15. The project uses the fee recorded on each order. The [independent audit](https://github.com/Narendra-Jogi/Zippto-Night-Owl-Analytics/actions/runs/51909549028) recomputed all 12 results from the original files.

**Why MySQL and DuckDB?** MySQL 8 verifies the queries against imported data. Streamlit runs the same 12 queries locally with DuckDB so the dashboard needs no database password.

**What if the download fails?** The dashboard retries once and checks the last saved copy again. If the server has no valid copy, it shows a summary and the PDF. The interactive filters need valid data.

**What should management do next?** Compare similar store areas with paid night service versus midnight closure. Track all-day contribution, late deliveries and cancellations. The original test only compared two delivery fees.
