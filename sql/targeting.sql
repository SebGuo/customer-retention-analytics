-- Cumulative queues. Rows overlap and must never be added together.
WITH ranked AS (
 SELECT top_pct, sum(accounts) OVER w AS contacts,
        sum(churned) OVER w AS events, sum(expected) OVER w AS scores,
        sum(accounts) OVER () AS population, sum(churned) OVER () AS all_events
 FROM risk_bands
 WINDOW w AS (ORDER BY top_pct ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
)
SELECT top_pct,contacts,events,population,all_events,contacts-events AS non_events,
       round(100.0*events/contacts,4) AS event_pct,
       round(100.0*events/all_events,4) AS capture_pct,
       round(1.0*events*population/(contacts*all_events),4) AS lift,
       round(1.0*contacts*all_events/population,4) AS random_events,
       round(scores,4) AS expected_events
FROM ranked ORDER BY top_pct;
