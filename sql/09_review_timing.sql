-- Q8: Was the kept (latest) review answered before the parcel arrived?
WITH timed AS (
    SELECT delay_group, review_score,
           CASE
             WHEN review_answered_ts IS NULL THEN 'Unknown'
             WHEN julianday(review_answered_ts) < julianday(delivered_ts) THEN 'Before delivery'
             ELSE 'At or after delivery'
           END AS review_timing
    FROM order_facts
    WHERE review_score IS NOT NULL
)
SELECT delay_group, review_timing,
       COUNT(*)                                                 AS reviews,
       ROUND(100.0 * COUNT(*)
             / SUM(COUNT(*)) OVER (PARTITION BY delay_group), 1) AS pct_of_group,
       ROUND(AVG(review_score), 2)                              AS avg_score,
       ROUND(100.0 * SUM(review_score <= 2) / COUNT(*), 1)      AS pct_1_2_star
FROM timed
GROUP BY delay_group, review_timing
ORDER BY delay_group, review_timing;
