# A/B test plan: contact customers when an order misses its estimated date

**Status: proposal. This test has not been run.** The numbers below come from historical data and are planning estimates. They can be reproduced with `python ab_test_sizing.py` (after `run_sql.py`).

## Why test it

Late orders get far more low ratings, and most low ratings on late orders are answered before delivery. The [published dataset description](https://github.com/spdrio/Brazilian-E-Commerce-Public-Dataset-by-Olist) (a GitHub copy) says the customer gets a satisfaction survey once the product is received or the estimated delivery date is due. For 69.8% of late delivered orders with a review, the latest review record was created 2 days after the estimated date (median 2 days). A message sent the day after a missed estimate could therefore reach many customers before the survey does. The historical data cannot show whether a message would change their ratings.

## Hypothesis

Sending a delay update the day after a missed estimated date changes the share of orders that receive a 1-2 star review. The hoped-for direction is down. A message could also make things worse, so the test is two-sided.

## Design

| Item | Plan |
|---|---|
| Who is eligible | Orders still undelivered at the start of the day after the estimated date, not cancelled, with no review answered yet |
| Split | 50/50 random, assigned by customer (`customer_unique_id`) so one person always gets the same treatment. Use each customer's first eligible order only |
| Treatment | One message with an apology and the latest delivery status. No voucher in the first test, so the effect of the message is measured on its own |
| Control | The current process |
| Primary metric | Share of **all assigned orders** with a 1-2 star review within 30 days of assignment. No review counts as "not low" |
| Secondary metrics | Review response rate, average score, share of 1-2 stars among responders |
| Guardrails | Support contacts, cancellations, refund requests, message opt-outs |

Counting all assigned orders matters: a message may change who answers the survey, so comparing only responders could mislead. Read the primary metric together with the response rate, because a fall caused only by fewer people answering is not evidence of happier customers.

## How many orders

Historical baseline: **61.2%** of 6,490 eligible late orders received a 1-2 star review (97.6% had a review). Two-sided test, 5% significance, 80% power, equal groups. The duration assumes that every eligible order is enrolled, at the September 2017 to August 2018 volume (average 486 a month, median 356, range 109 to 1,409).

| Absolute drop to detect | Orders per group | Total | Months at average volume | Months at median volume |
|---|---:|---:|---:|---:|
| 3 points | 4,196 | 8,392 | 17.3 | 23.5 |
| 5 points | 1,522 | 3,044 | 6.3 | 8.5 |
| 10 points | 386 | 772 | 1.6 | 2.2 |

**Suggested starting point:** plan to detect a 5-point drop (about 3,044 orders). It is a planning choice, not a predicted effect. The business should confirm the smallest drop worth acting on, given the cost of sending messages. Add the 30-day follow-up to the enrolment time.

## Analysis and decision

1. Check that the groups are about equal in size and similar in state, price, freight and days past the estimate at assignment.
2. Analyse everyone as assigned, including messages that failed to send.
3. Report the difference between groups with a 95% confidence interval, then run a two-proportion z-test.
4. Set the sample size before the start. Do not stop early because an interim result looks good. Guardrail monitoring for harm can continue throughout.
5. Roll out only if low reviews fall by an amount the business considers worthwhile and the guardrails do not worsen. If the interval is too wide to tell, report the result as inconclusive.

Subgroups, such as state or days late, are exploratory only.

## Limits of this plan

- The baseline uses orders that were eventually delivered. Orders never delivered are missing, so a live test's baseline and volume may differ.
- Eligibility is reconstructed from dates. The data does not show what messages customers already received.
- Volume was very uneven by month, so the real duration could be much shorter or longer.
- Survey timing and delivery operations may have changed since 2018. Both need checking before a live test.
