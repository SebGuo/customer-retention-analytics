-- Uniform relative reductions are hypothetical. Historical churn has no treatment labels.
WITH cases AS (
 SELECT t.*, a.*, contacts*contact_cost AS spend,
        events*effect_pct/100.0 AS saved, random_events*effect_pct/100.0 AS untargeted_saved
 FROM targeting t CROSS JOIN assumptions a
)
SELECT top_pct,contacts,events,effect_pct,contact_cost,value_per_save,spend,
 round(saved,3) AS retained,
 round(saved*value_per_save-spend,2) AS net,
 round(untargeted_saved*value_per_save-spend,2) AS untargeted_net,
 round(100.0*spend/(events*value_per_save),4) AS break_even_relative_pct,
 round(100.0*contact_cost/value_per_save,4) AS break_even_points
FROM cases ORDER BY top_pct,contact_cost,value_per_save,effect_pct;
