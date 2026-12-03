# Olist: Do Late Deliveries Hurt Customer Reviews, and Where Should Olist Fix First?

**Business question:** How strongly are late deliveries linked to bad reviews, and where should Olist act first? Based on about 100K orders from a Brazilian marketplace (2016 to 2018), analysed with SQL, Python and Power BI.

## TL;DR for a manager

- About 1 in 15 delivered orders arrives late. When an order is 4+ days late, 3 out of 4 customers leave a 1-2 star review. For on-time orders it is fewer than 1 in 10.
- Most of those bad reviews are written while the customer is still waiting for the parcel. The anger is about the wait and the silence, not the product.
- Start with the Sao Paulo to Rio de Janeiro route, and test messaging customers as soon as an order misses its promised date.

## Key findings

1. **Late orders get far more low ratings.** 74.8% of reviews for orders 4+ days late were 1-2 stars, versus 9.3% for on-time orders.
2. **Timing changes the picture.** 90.7% of low reviews on late orders were answered before delivery (Olist's survey goes out on receipt or when the estimated date is due). The adjusted gap between late and on-time orders is about 53 points across all reviews, and about 10 points among reviews answered at or after delivery. This comparison is descriptive, not proof of cause.
3. **One lane stands out for audit.** Sao Paulo to Rio de Janeiro has the second-most late seller-order pairs (1,157) and a 14.0% late rate. Sao Paulo to Sao Paulo has more (1,431), but a 4.6% late rate.

**Which number is which**

| Number | What it measures | Type |
|---|---|---|
| 74.8% vs 9.3% | Share of 1-2 star reviews: orders 4+ days late vs on time | Raw (no controls) |
| 62.4% vs 9.4% | Predicted 1-2 star rate for all late orders (1-3 and 4+ days) vs the same orders if on time | Adjusted (regression) |
| +53 points | The gap between those two adjusted rates, all reviews | Adjusted |
| +10 points | The same adjusted gap, only reviews answered at or after delivery | Adjusted, descriptive split |

The raw 74.8% covers only 4+ days late orders; the adjusted 62.4% covers every late order, which is why it is lower.

## Recommended actions

1. Audit carriers and handoffs on the Sao Paulo to Rio de Janeiro lane.
2. Review delivery estimates for the highest-late-rate states and lanes.
3. Contact customers once the estimated date passes without delivery, and A/B test the effect ([test plan](docs/ab_test_plan.md)).

See [all recommendations and evidence](#recommendations-in-priority-order).

![Review timing: 1-2 star share by delay group, before versus at or after delivery](images/dashboard_1_review_timing.png)

*Page 1 of the 4-page Power BI report. See [the other three pages](#dashboard).*

## Findings

- 97.0% of orders are delivered. 6.8% of delivered orders arrive after the estimated date.
- **Reviews fall as delays grow.** Average score is 4.29 on time, 3.29 when 1-3 days late, and 1.85 when 4+ days late.
- **The effect holds after controls.** Adjusted for price, freight, product weight, items in the order and customer state, late orders are predicted to get a 1-2 star review 62.4% of the time, against 9.4% if the same orders had arrived on time (bootstrap 95% CI for the gap: +51.7 to +54.3 points). This includes reviews answered before delivery; see the timing section below.
- **Late orders cluster in specific lanes.** Sao Paulo to Sao Paulo has the most late seller-order pairs (1,431, 21.9% of the total) but a low late rate (4.6%). Sao Paulo to Rio de Janeiro is second (1,157, 17.7%) with a 14.0% late rate across 8,274 pairs, so it is prioritised for audit.
- **Some states are much worse.** Late rate by customer state (states with 500+ delivered orders): Maranhao 17.4%, Ceara 13.8%, Bahia 12.2%, Rio de Janeiro 12.1%, Para 11.2%.
- **Repeat buying is rare, and slightly lower after a very late first order.** Only about 3% of customers ordered more than once. Counting new orders placed after the first delivery and within 180 days of the first purchase, 1.75% of customers with an on-time first order bought again, versus 1.04% after a first order 4+ days late. Repeat-purchase figures use delivered orders with a delivery date only, so "first" and "repeat" orders refer to these.
- **Customer value is mostly one-time.** 97.0% of customers bought once. Lapsed high-value one-time buyers are 14.7% of customers and 27.4% of revenue.
- **Late rates varied sharply by month.** By purchase month, the late rate reached 12.4% in November 2017, 14.1% in February 2018 and 19.0% in March 2018. The low-review share was also higher in those months (16.6%, 19.4% and 21.2%). Delivered orders only.

## When were the reviews answered?

Each order's latest review, comparing the answer time with the delivery time:

| Delivery | Answered before delivery: reviews | 1-2 star | Answered at or after delivery: reviews | 1-2 star |
|---|---:|---:|---:|---:|
| On time | 180 | 17.2% | 89,263 | 9.3% |
| Late 1-3 days | 416 | 78.8% | 1,436 | 18.6% |
| Late 4+ days | 4,057 | 80.9% | 472 | 22.0% |

- Many low ratings on late orders were given while the customer was still waiting. They are not ratings of a completed delivery.
- Survey design matters here. The [published dataset description](https://github.com/spdrio/Brazilian-E-Commerce-Public-Dataset-by-Olist) (a GitHub copy) says customers get the survey once they receive the product or the estimated delivery date is due. For 69.8% of late delivered orders with a review, the latest review record was created 2 days after the estimated date.
- In the same regression controls, limited to reviews answered at or after delivery, predicted low-review risk for late orders is 19.4% versus 9.3% if on time (about 10 points; odds ratios 2.3 for 1-3 days late and 2.8 for 4+ days late). No confidence interval was calculated for this gap.
- The pattern is similar when each order's earliest review is used instead.
- This split is descriptive. Delay can affect when a customer answers, so the two groups are not directly comparable, and the 10-point figure is not the "true" causal effect.

## Statistical checks

**Are the review gaps real?** Share of orders with a 1-2 star review (95% Wilson confidence intervals):

| Delivery | Orders | 1-2 star | 95% CI |
|---|---:|---:|---|
| On time | 89,427 | 9.3% | 9.1% to 9.5% |
| Late 1-3 days | 1,852 | 32.1% | 30.0% to 34.3% |
| Late 4+ days | 4,529 | 74.8% | 73.5% to 76.0% |

(The SQL query counts 16 more on-time orders because the regression drops orders with no product weight.)

**Is it just price, freight, weight or location?** A logistic regression controlling for those gives odds ratios versus on-time of 4.9 (95% CI 4.4 to 5.4) for 1-3 days late and 30.1 (28.0 to 32.4) for 4+ days late.

**Does it hold everywhere?** In each of the 8 largest states the gap is positive, from +42.9 points (Parana) to +62.3 points (Distrito Federal). Using only single-item orders, the 4+ days late odds ratio is 35.1 (32.6 to 37.9).

**Do late first orders reduce repeat purchases?** Possibly, but the evidence is thin:

| First order | Customers | Repeat within 180 days of first purchase | 95% CI |
|---|---:|---:|---|
| On time | 52,215 | 1.75% | 1.64% to 1.87% |
| Late 1-3 days | 1,022 | 1.66% | 1.04% to 2.65% |
| Late 4+ days | 2,797 | 1.04% | 0.72% to 1.49% |

On time versus 4+ days late: p < 0.01 (two-proportion z-test). Adjusted for price, freight and state, late first orders have an odds ratio of 0.72 for repeat buying (95% CI 0.53 to 0.98). Within Sao Paulo only: 2.02% on time versus 1.37% for any late delivery. Only 29 customers in the 4+ days group came back, so treat this as a signal, not a finding to build on alone.

**Cohort retention is very low.** For every 2017 monthly cohort, fewer than 1% of customers ordered again in any single later month (month 1, 2, 3 or 6).

## Impact sizing (assumption-based, not a forecast)

Six lanes in the top-15 list are late more than 10% of the time. If they matched the overall 6.8% late rate, there would be about 990 fewer late orders. The bad-review saving depends on which gap is used:

| Gap applied | Extra bad-review risk | Fewer 1-2 star reviews | Share of all 1-2 star reviews |
|---|---:|---:|---:|
| Reviews answered at or after delivery | +10 points | about 100 | about 1% |
| All reviews | +53 points | about 526 | about 4% |

The lower figure counts only customers who rated after receiving the order; the upper one also counts ratings given while customers were still waiting. Both assume the gap is causal, which these data cannot prove, so treat the range as illustrative.

## Recommendations (in priority order)

| # | Action | Where | Evidence | Next step |
|---|---|---|---|---|
| 1 | Audit carriers and handoffs on the Sao Paulo to Rio de Janeiro lane | SP to RJ (8,274 orders) | 14.0% late, 17.7% of all late seller-order pairs | Compare carrier and seller performance inside the lane |
| 2 | Review delivery estimates for the highest-late-rate states and lanes | MA, CE, BA, RJ and the lanes above 10% late | Late rates of 12% to 17% by state (up to 19% on some lanes) | A/B test longer promised dates against conversion |
| 3 | Contact customers as soon as an order passes its estimated date without delivery | All lanes | Of 1-2 star reviews on orders that ended 4+ days late, 0.2% were answered before day 1 past the estimate and 52.2% before day 4 | A/B test an update, apology or voucher; measure ratings for all contacted orders |
| 4 | Review the sellers associated with the most late orders in their state | SP seller 4a3ca931 (1,772 orders, 9.7% late); MA seller 06a2c3af (389 orders, 19.0% late) | See `outputs/05_seller_rank_in_state.csv` | Check whether the delay is at the seller or the carrier |

## Dashboard

Pages 2 to 4 of the Power BI report (page 1 is shown at the top).

**2. Delivery delay:** 1-2 star share by delay group, with a customer state filter.

![Delivery delay: 1-2 star share by delay group and late delivery rate](images/dashboard_2_delivery_delay.png)

**3. Monthly trend:** late rate, 1-2 star share and delivered orders by purchase month.

![Monthly trend: late rate, 1-2 star share and delivered orders, Jan 2017 to Aug 2018](images/dashboard_3_monthly_trend.png)

**4. Where to act:** lanes, states and recommendations.

![Where to act: worst lanes, late rate by customer state and recommendations](images/dashboard_4_where_to_act.png)

## Method

- **SQL (SQLite):** a single `order_facts` table (one row per delivered order) built with CTEs and `ROW_NUMBER()`, then queries for review score by delay, late rate by state with `RANK()`, worst lanes, sellers ranked within state, repeat purchase, cohort retention and RFM segments. Repeat purchase uses `customer_unique_id` (the `customer_id` changes on every order), requires the repeat order to be placed after the first delivery and within 180 days of the first purchase, breaks ties in purchase time by `order_id`, and only counts customers whose first purchase is at least 180 days before the last purchase in the data.
- **Python:** Wilson confidence intervals, logistic regression with state and product controls, percentile bootstrap CIs for the adjusted effect, overall and for reviews answered at or after delivery (1,000 resamples each), within-state and single-item robustness checks, a z-test, and the impact sizing.
- **Filters:** the state table includes customer states with 500+ delivered orders (top 10 by late rate). The lane table includes lanes with 300+ seller-order pairs (top 15 by late count). The seller table includes sellers with 50+ orders (up to the top 2 per state, 15 rows shown).
- **Delay definition:** delivered date minus estimated date, compared at date level. Late means after the estimated date.
- **Power BI:** a 4-page dashboard covering review timing, delivery delay, monthly trends, and where to act. The review timing, delivery delay and monthly pages use `dashboard_data.csv`, created by `export_dashboard_data.py`. The `.pbix` file is not included.

## Data

Kaggle: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (about 100K orders, 2016 to 2018). Seven of the nine files are used (the geolocation file is not needed).

## How to reproduce

```bash
pip install -r requirements.txt
# download the Olist CSVs from Kaggle into data/raw/
python run_sql.py      # loads SQLite, runs sql/*.sql, writes outputs/*.csv
python analysis.py     # statistics, charts in images/, outputs/analysis_results.txt
python export_dashboard_data.py   # dashboard_data.csv for Power BI
python ab_test_sizing.py          # numbers in docs/ab_test_plan.md
```

## Repo layout

```text
.
├── README.md
├── requirements.txt
├── run_sql.py
├── analysis.py
├── export_dashboard_data.py
├── ab_test_sizing.py
├── docs/           A/B test plan
├── sql/            numbered queries, 00 builds the base table
├── outputs/        result tables and analysis_results.txt
├── images/         dashboard screenshots
└── data/raw/       Olist CSVs (not committed, see .gitignore)
```

## Limits

- Review timing matters: most low reviews on late orders were answered before delivery.
- These are associations, not proof of cause. Lateness is measured against Olist's own estimate, so the data cannot separate "late" from "slow".
- Product category is not controlled for (product weight is used as a rough proxy), and other drivers such as seller quality could matter.
- Reviews are voluntary, so they reflect customers who chose to review.
- Only about 3% of customers ordered twice, so repeat-purchase results rest on small counts.
- Lanes are seller state to customer state (a coarse level), and lane counts are seller-order pairs, so the sizing is approximate.
- Historical snapshot of one marketplace from 2016 to 2018.

## Next step

Run an A/B test of contacting customers when an order passes its estimated date (recommendation 3). The data cannot show whether contact would change ratings. The [A/B test plan](docs/ab_test_plan.md) sets out the design, metrics and sample size: about 3,044 orders to detect a 5-point drop from a 61.2% historical baseline. The test has not been run.
