-- Q10: For 1-2 star reviews on orders 4+ days late, how many were already answered
-- before a given day? Day 0 = estimated delivery date.
WITH low AS (
    SELECT CAST(julianday(date(review_answered_ts))
              - julianday(date(delivered_ts, '-' || delay_days || ' days')) AS INTEGER) AS answer_day
    FROM order_facts
    WHERE delay_days >= 4 AND review_score <= 2
)
SELECT COUNT(*)                                            AS low_reviews,
       ROUND(100.0 * SUM(answer_day < 1) / COUNT(*), 1)    AS pct_before_day_1,
       ROUND(100.0 * SUM(answer_day < 4) / COUNT(*), 1)    AS pct_before_day_4
FROM low;
