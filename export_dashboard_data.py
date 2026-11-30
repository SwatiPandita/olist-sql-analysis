"""Create dashboard_data.csv (one row per delivered order) for the Power BI pages.
Run run_sql.py first: it builds the order_facts table in olist.db.

Usage:  python export_dashboard_data.py
"""
import sqlite3
import numpy as np
import pandas as pd

con = sqlite3.connect("olist.db")
d = pd.read_sql_query(
    """SELECT order_id, customer_state, purchase_ts, delay_group, delay_days,
              review_score, delivered_ts, review_answered_ts
       FROM order_facts""", con)
con.close()

has_review = d["review_score"].notna()
d["late"] = (d["delay_days"] > 0).astype(int)
d["low_review"] = (d["review_score"] <= 2).astype("Int64").where(has_review)
before = pd.to_datetime(d["review_answered_ts"]) < pd.to_datetime(d["delivered_ts"])
d["review_timing"] = pd.Series(
    np.where(before, "Before delivery", "At or after delivery")).where(has_review)
d["review_score"] = d["review_score"].astype("Int64")

d.to_csv("dashboard_data.csv", index=False)
print(f"wrote dashboard_data.csv: {len(d):,} rows")
