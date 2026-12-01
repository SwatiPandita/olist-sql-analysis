"""Numbers behind docs/ab_test_plan.md. Run run_sql.py first.

Usage:  python ab_test_sizing.py
"""
import sqlite3
from math import ceil, sqrt
import pandas as pd
from scipy.stats import norm

con = sqlite3.connect("olist.db")
facts = pd.read_sql_query(
    "SELECT order_id, delay_days, review_score, review_answered_ts FROM order_facts", con)
orders = pd.read_sql_query(
    "SELECT order_id, order_estimated_delivery_date AS estimated_ts FROM orders", con)
reviews = pd.read_sql_query(
    "SELECT order_id, review_creation_date, review_answer_timestamp FROM order_reviews", con)
con.close()

late = facts[facts["delay_days"] > 0].merge(orders, on="order_id", how="left")
estimated_day = pd.to_datetime(late["estimated_ts"]).dt.normalize()
trigger = estimated_day + pd.Timedelta(days=1)   # start of the day after the estimate
answered_early = pd.to_datetime(late["review_answered_ts"]) < trigger
eligible = late[~answered_early]
# every eligible order is in the denominator; no review counts as "not low"
baseline = (eligible["review_score"] <= 2).mean()

print(f"Late delivered orders: {len(late):,}")
print(f"Review already answered at trigger: {int(answered_early.sum()):,}")
print(f"Eligible orders: {len(eligible):,}")
print(f"Eligible with a review: {eligible['review_score'].notna().mean():.1%}")
print(f"Baseline: share of eligible orders with a 1-2 star review: {baseline:.1%}")

# date the latest review record was created, relative to the estimated date
latest = (reviews.sort_values(["order_id", "review_answer_timestamp"])
          .drop_duplicates("order_id", keep="last"))
g = late.merge(latest, on="order_id")
gap = (pd.to_datetime(g["review_creation_date"]).dt.normalize()
       - pd.to_datetime(g["estimated_ts"]).dt.normalize()).dt.days
print(f"Late orders with a review: {len(g):,}; review created 2 days after estimate: "
      f"{(gap == 2).mean():.1%} (median {gap.median():.0f} days)")


def per_group(p1, drop, alpha=0.05, power=0.80):
    """Orders per group for a two-sided two-proportion z-test."""
    p2 = p1 - drop
    pbar = (p1 + p2) / 2
    top = (norm.ppf(1 - alpha / 2) * sqrt(2 * pbar * (1 - pbar))
           + norm.ppf(power) * sqrt(p1 * (1 - p1) + p2 * (1 - p2)))
    return ceil((top / drop) ** 2)


month = pd.to_datetime(eligible["estimated_ts"]).dt.to_period("M")
year = (month.value_counts()
        .reindex(pd.period_range("2017-09", "2018-08", freq="M"), fill_value=0))
print(f"\nEligible per month, Sep 2017 to Aug 2018 (by estimated date): total {year.sum():,}, "
      f"average {year.mean():.0f}, median {year.median():.0f}, "
      f"lowest {year.min():,}, highest {year.max():,}")

print("\nDrop to detect | per group | total | months at average volume | months at median volume")
for points in (3, 5, 10):
    n = per_group(baseline, points / 100)
    print(f"{points:>2} points      | {n:>9,} | {2*n:>5,} | {2*n/year.mean():>5.1f} | "
          f"{2*n/year.median():>5.1f}")
