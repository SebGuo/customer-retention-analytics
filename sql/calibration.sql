WITH grouped AS (
 SELECT ((top_pct-1)/10+1)*10 AS end_pct,
        sum(accounts) AS accounts, sum(churned) AS events, sum(expected) AS expected
 FROM risk_bands GROUP BY ((top_pct-1)/10+1)*10
)
SELECT end_pct,accounts,events,round(100.0*events/accounts,3) AS observed_pct,
       round(100.0*expected/accounts,3) AS model_pct,
       round(100.0*(expected-events)/accounts,3) AS error_pp
FROM grouped ORDER BY end_pct;
