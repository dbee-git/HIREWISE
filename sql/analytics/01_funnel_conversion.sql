-- Business question: Where do candidates drop out of the hiring funnel?

WITH stages AS (
 SELECT CASE stage WHEN 'applied' THEN 1 WHEN 'screened' THEN 2 WHEN 'interview' THEN 3
   WHEN 'offer' THEN 4 WHEN 'hired' THEN 5 END AS ord, stage FROM applications
   WHERE stage NOT IN ('rejected','withdrawn'))
SELECT stage, COUNT(*) AS at_stage,
 ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS pct_of_active
FROM stages GROUP BY ord, stage ORDER BY ord;
